// Shared theme: Tailwind config, fonts and global styles (used by every page)
tailwind.config = {
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        "on-tertiary-fixed-variant": "#005321", "inverse-surface": "#dde2f8", "on-secondary": "#002e6a",
        "error": "#ffb4ab", "tertiary-fixed-dim": "#4ae176", "surface-bright": "#33394a",
        "primary-fixed": "#c4e7ff", "on-surface-variant": "#bdc8d1", "inverse-primary": "#00668a",
        "surface-container-highest": "#2f3445", "primary-container": "#38bdf8", "outline": "#87929a",
        "secondary-fixed": "#d8e2ff", "primary": "#8ed5ff", "surface-dim": "#0d1322",
        "error-container": "#93000a", "outline-variant": "#3e484f", "secondary": "#adc6ff",
        "surface-tint": "#7bd0ff", "inverse-on-surface": "#2a3040", "on-primary": "#00354a",
        "on-secondary-container": "#e6ecff", "on-tertiary-fixed": "#002109", "surface": "#0d1322",
        "on-error-container": "#ffdad6", "surface-container-lowest": "#080e1d",
        "on-secondary-fixed-variant": "#004395", "on-tertiary": "#003915", "surface-variant": "#2f3445",
        "on-background": "#dde2f8", "on-primary-container": "#004965", "on-primary-fixed-variant": "#004c69",
        "secondary-container": "#0566d9", "on-surface": "#dde2f8", "surface-container-high": "#242a3a",
        "background": "#0d1322", "surface-container": "#191f2f", "on-secondary-fixed": "#001a42",
        "tertiary-container": "#2ccb63", "tertiary": "#52e87c", "tertiary-fixed": "#6bff8f",
        "on-primary-fixed": "#001e2c", "on-tertiary-container": "#004f20", "secondary-fixed-dim": "#adc6ff",
        "primary-fixed-dim": "#7bd0ff", "on-error": "#690005", "surface-container-low": "#151b2b"
      },
      borderRadius: { DEFAULT: "0.25rem", lg: "0.5rem", xl: "0.75rem", full: "9999px" },
      spacing: {
        "margin": "1.5rem", "space-sm": "0.5rem", "space-md": "1rem", "space-lg": "1.5rem",
        "gutter": "1rem", "space-xs": "0.25rem", "space-xl": "2rem"
      },
      fontFamily: {
        "headline-md": ["Inter"], "display-lg": ["Inter"], "label-lg": ["Inter"], "metric-lg": ["Inter"],
        "label-sm": ["Inter"], "body-lg": ["Inter"], "metric-md": ["Inter"], "label-md": ["Inter"],
        "headline-lg": ["Inter"], "display-lg-mobile": ["Inter"], "body-sm": ["Inter"],
        "body-md": ["Inter"], "headline-sm": ["Inter"]
      },
      fontSize: {
        "headline-md": ["20px", { lineHeight: "28px", letterSpacing: "-0.01em", fontWeight: "600" }],
        "display-lg": ["36px", { lineHeight: "44px", letterSpacing: "-0.02em", fontWeight: "700" }],
        "label-lg": ["14px", { lineHeight: "20px", letterSpacing: "0.01em", fontWeight: "500" }],
        "metric-lg": ["32px", { lineHeight: "38px", letterSpacing: "-0.02em", fontWeight: "700" }],
        "label-sm": ["11px", { lineHeight: "14px", letterSpacing: "0.04em", fontWeight: "600" }],
        "body-lg": ["16px", { lineHeight: "24px", letterSpacing: "0em", fontWeight: "400" }],
        "metric-md": ["20px", { lineHeight: "26px", letterSpacing: "-0.01em", fontWeight: "600" }],
        "label-md": ["12px", { lineHeight: "16px", letterSpacing: "0.02em", fontWeight: "500" }],
        "headline-lg": ["24px", { lineHeight: "32px", letterSpacing: "-0.015em", fontWeight: "600" }],
        "display-lg-mobile": ["28px", { lineHeight: "36px", letterSpacing: "-0.02em", fontWeight: "700" }],
        "body-sm": ["12px", { lineHeight: "16px", letterSpacing: "0.01em", fontWeight: "400" }],
        "body-md": ["14px", { lineHeight: "20px", letterSpacing: "0em", fontWeight: "400" }],
        "headline-sm": ["16px", { lineHeight: "24px", letterSpacing: "0em", fontWeight: "600" }]
      }
    }
  }
};

document.head.insertAdjacentHTML('beforeend', `
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet">
  <style>
    body { font-family: 'Inter', sans-serif; }
    .tabular-nums { font-variant-numeric: tabular-nums; }
    .xray-grid-bg {
      background-image:
        linear-gradient(to right, rgba(56, 189, 248, 0.05) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(56, 189, 248, 0.05) 1px, transparent 1px);
      background-size: 32px 32px;
    }
  </style>
`);
