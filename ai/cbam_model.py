"""Same architecture (and layer names) as 03_Classifiers_Attention.ipynb."""
import torch
import torch.nn as nn
from torchvision.models import resnet50


class ChannelAttention(nn.Module):
    def __init__(self, channels, reduction=16):
        super().__init__()
        hidden = max(channels // reduction, 8)
        self.average_pool = nn.AdaptiveAvgPool2d(1)
        self.maximum_pool = nn.AdaptiveMaxPool2d(1)
        self.shared_network = nn.Sequential(
            nn.Conv2d(channels, hidden, 1, bias=False), nn.ReLU(inplace=True),
            nn.Conv2d(hidden, channels, 1, bias=False))
        self.activation = nn.Sigmoid()

    def forward(self, x):
        average = self.shared_network(self.average_pool(x))
        maximum = self.shared_network(self.maximum_pool(x))
        return x * self.activation(average + maximum)


class SpatialAttention(nn.Module):
    def __init__(self, kernel_size=7):
        super().__init__()
        self.convolution = nn.Conv2d(2, 1, kernel_size, padding=kernel_size // 2, bias=False)
        self.activation = nn.Sigmoid()

    def forward(self, x):
        pooled = torch.cat([x.mean(1, keepdim=True), x.max(1, keepdim=True).values], dim=1)
        return x * self.activation(self.convolution(pooled))


class CBAM(nn.Module):
    def __init__(self, channels, reduction=16, kernel_size=7):
        super().__init__()
        self.channel_attention = ChannelAttention(channels, reduction)
        self.spatial_attention = SpatialAttention(kernel_size)

    def forward(self, x):
        return self.spatial_attention(self.channel_attention(x))


class ClassifierWithAttention(nn.Module):
    def __init__(self, backbone_name="resnet50", number_of_classes=12,
                 pretrained=False, reduction=16, kernel_size=7):
        super().__init__()
        if backbone_name != "resnet50":
            raise ValueError(f"Unsupported backbone: {backbone_name}")
        self.backbone_name = backbone_name
        self.number_of_classes = number_of_classes
        self.backbone = resnet50(weights=None)
        self.attention = nn.ModuleList([
            CBAM(channels, reduction, kernel_size)
            for channels in (256, 512, 1024, 2048)
        ])
        in_features = self.backbone.fc.in_features
        self.backbone.fc = nn.Identity()
        self.classifier = nn.Linear(in_features, number_of_classes)

    def forward_features(self, images):
        backbone = self.backbone
        features = backbone.maxpool(backbone.relu(backbone.bn1(backbone.conv1(images))))
        stages = (backbone.layer1, backbone.layer2, backbone.layer3, backbone.layer4)
        for stage, attention in zip(stages, self.attention):
            features = attention(stage(features))
        return features

    def forward(self, images):
        features = self.backbone.avgpool(self.forward_features(images))
        return self.classifier(torch.flatten(features, 1))
