# BagGuard AI

## التشغيل
1. انسخ ملف `maskrcnn_best.pt` الناتج من Notebook الكشف إلى `models/maskrcnn_best.pt`.
2. انسخ ملف `03_resnet50_cbam_stage2_best.pt` الناتج من Notebook التصنيف إلى `models/03_resnet50_cbam_stage2_best.pt`.
3. ثبّت المتطلبات: `pip install -r requirements.txt`.
4. شغّل: `python app.py` ثم افتح `http://127.0.0.1:5000`.

## ملفات الموديلات المطلوبة
- `models/maskrcnn_best.pt`: أوزان Mask R-CNN ResNet50 FPN V2 المدربة.
- `models/03_resnet50_cbam_stage2_best.pt`: أوزان ResNet50 + CBAM، أفضل checkpoint للمرحلة الثانية Stage 2.
- لا يتم تضمين ملفات الأوزان في هذا الأرشيف؛ أضفها يدويًا بسبب حجمها.

يتم تحميل الموديلين مرة واحدة عند بدء Flask. إذا كان أي checkpoint غير موجود أو غير مطابق للمعمارية/ترتيب الفئات، سيظهر خطأ واضح عند بدء التطبيق بدلًا من إعطاء نتائج وهمية.

## Classification pipeline
`X-ray -> Mask R-CNN -> detections -> one bounding-box crop per detected object -> ResNet50 + CBAM -> softmax -> top-1 label + confidence + top-3 -> UI`

إعدادات التصنيف مطابقة لـ `03_Classifiers_Attention.ipynb`:
- Architecture: ResNet50 مع CBAM بعد كل residual stage.
- Input size: `224 x 224`.
- Evaluation transform: RGB، ثم Resize للصورة كاملة إلى `224 x 224`، ثم تحويل القيم إلى `[0, 1]`، ثم ImageNet normalization. لا يوجد Center Crop.
- Mean: `(0.485, 0.456, 0.406)`؛ Std: `(0.229, 0.224, 0.225)`.
- Checkpoint: `model_state_dict` مع `class_names`, `backbone_name`, `number_of_classes`, `image_size`.
- Top-3 probabilities تُرسل مع كل نتيجة.

## ربط الكشف بالتصنيف
- Mask R-CNN يحدد كل جسم ويرجع Bounding Box وMask وDetector Label.
- يتم إنشاء Crop مستقل لكل Bounding Box مع هامش `CROP_MARGIN` من الصورة الأصلية.
- يتم تصنيف جميع الـ Crops في Batch واحد مع الحفاظ على نفس ترتيب الـ detections.
- `class_name` و`confidence` المعروضان على الـ Label مصدرهما موديل التصنيف.
- `detector_label` يظل محفوظًا للمقارنة والمراجعة. إذا اختلف الموديلان أو قلت ثقة التصنيف عن `REVIEW_THRESHOLD`، يتم تعيين `needs_review`.

## أهم الإعدادات (`config.py`)
- `DETECTOR_WEIGHTS`: مسار أوزان Mask R-CNN.
- `CLASSIFIER_WEIGHTS`: مسار أوزان ResNet50 + CBAM.
- `CROP_MARGIN`: هامش القص حول الجسم (افتراضيًا 10%).
- `DETECTION_THRESHOLD`: حد قبول الكشف.
- `REVIEW_THRESHOLD`: حد الثقة الذي بعده يحتاج الجسم إلى مراجعة.
- `USE_DUMMY_CLASSIFIER = False`: يستخدم الموديل الحقيقي. لا تغيّره إلى True إلا لاختبار الـ dummy القديم.

## API
| Method | URL | الوظيفة |
|---|---|---|
| POST | `/api/inspection/analyze` | رفع صورة (field: `image`) وتحليلها |
| GET | `/api/inspection/{id}` | النتيجة |
| GET | `/api/inspection/{id}/image` | الصورة |
| GET | `/api/inspection/{id}/crop/{object_id}` | قص الجسم |
| GET | `/api/inspection/{id}/report.png` | تقرير مرسوم عليه النتائج |
| POST | `/api/inspection/{id}/decision` | قرار الموظف |
