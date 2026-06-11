---
name: Aegis Sentinel
colors:
  surface: '#00132f'
  surface-dim: '#00132f'
  surface-bright: '#273958'
  surface-container-lowest: '#000e26'
  surface-container-low: '#061b39'
  surface-container: '#0b1f3d'
  surface-container-high: '#172a48'
  surface-container-highest: '#233554'
  on-surface: '#d7e3ff'
  on-surface-variant: '#bacac3'
  inverse-surface: '#d7e3ff'
  inverse-on-surface: '#1e304f'
  outline: '#85948e'
  outline-variant: '#3c4a45'
  surface-tint: '#38debb'
  primary: '#ffffff'
  on-primary: '#00382d'
  primary-container: '#5ffbd6'
  on-primary-container: '#00725e'
  inverse-primary: '#006b58'
  secondary: '#a9c7ff'
  on-secondary: '#003064'
  secondary-container: '#026bd2'
  on-secondary-container: '#ebf0ff'
  tertiary: '#ffffff'
  on-tertiary: '#20304f'
  tertiary-container: '#d8e2ff'
  on-tertiary-container: '#556486'
  error: '#ffb4ab'
  on-error: '#690005'
  error-container: '#93000a'
  on-error-container: '#ffdad6'
  primary-fixed: '#5ffbd6'
  primary-fixed-dim: '#38debb'
  on-primary-fixed: '#002019'
  on-primary-fixed-variant: '#005142'
  secondary-fixed: '#d6e3ff'
  secondary-fixed-dim: '#a9c7ff'
  on-secondary-fixed: '#001b3e'
  on-secondary-fixed-variant: '#00468c'
  tertiary-fixed: '#d8e2ff'
  tertiary-fixed-dim: '#b6c6ed'
  on-tertiary-fixed: '#091b39'
  on-tertiary-fixed-variant: '#374767'
  background: '#00132f'
  on-background: '#d7e3ff'
  surface-variant: '#233554'
typography:
  display-lg:
    fontFamily: Inter
    fontSize: 48px
    fontWeight: '700'
    lineHeight: '1.1'
    letterSpacing: -0.02em
  headline-md:
    fontFamily: Inter
    fontSize: 24px
    fontWeight: '600'
    lineHeight: '1.3'
    letterSpacing: -0.01em
  body-main:
    fontFamily: Inter
    fontSize: 16px
    fontWeight: '400'
    lineHeight: '1.6'
    letterSpacing: 0em
  label-caps:
    fontFamily: Space Grotesk
    fontSize: 12px
    fontWeight: '500'
    lineHeight: '1.0'
    letterSpacing: 0.1em
  code-data:
    fontFamily: Space Grotesk
    fontSize: 14px
    fontWeight: '400'
    lineHeight: '1.4'
    letterSpacing: 0em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  base: 4px
  xs: 8px
  sm: 16px
  md: 24px
  lg: 40px
  xl: 64px
  gutter: 24px
  margin: 32px
---

## Brand & Style

This design system is engineered for high-stakes enterprise environments where security, reliability, and technological sophistication are paramount. The brand personality is authoritative yet innovative—evoking the feeling of a high-end command center rather than a standard administrative tool.

The visual style merges **Corporate Modernism** with **Glassmorphism**. It utilizes a "Deep Tech" aesthetic, characterized by dark, layered surfaces that suggest depth and complexity without sacrificing clarity. Every interface element is designed to feel intentional and precise, establishing a sense of "Cyber-Physical" security. The atmosphere is serious and credible, utilizing light and transparency to guide the user's focus toward critical biometric data and system statuses.

## Colors

The palette is rooted in a spectrum of deep, nocturnal blues to maintain a professional "Dark Mode" that avoids the harshness of pure black. 

- **Foundation:** The deepest navy (#0A192F) serves as the base canvas, with slightly lighter charcoal (#233554) used for structural grouping.
- **Accents:** Vibrant Cyan (#64FFDA) is reserved for "Active" states, "Success" indicators, and biometric scan highlights. Electric Blue (#4D96FF) is used for primary actions and informational callouts.
- **Typography:** Soft White (#CCD6F6) provides high-contrast legibility for primary content, while Cool Silver (#8892B0) is used for metadata and secondary labels to establish a clear information hierarchy.

## Typography

The system utilizes **Inter** for its primary engine, providing a neutral, systematic, and highly legible foundation necessary for complex data tables and security logs. For technical data points, IDs, and secondary labels, **Space Grotesk** is introduced to inject a subtle futuristic, geometric edge that aligns with the biometric theme.

Typography should follow a strict hierarchy:
- **Headlines:** Bold and tight-tracking to feel impactful.
- **Data Points:** Use Space Grotesk in all-caps for labels to differentiate "Machine" data from "User" content.
- **Paragraphs:** Generous line-height (1.6) to ensure readability against dark backgrounds.

## Layout & Spacing

This design system employs a **Fixed Grid** model for centralized dashboards and a **Fluid Grid** for data-heavy monitoring screens. A 12-column system is the standard, with elements typically spanning 3, 4, 6, or 12 columns.

The spacing rhythm is based on a **4px baseline**, ensuring all components align perfectly. Use generous outer margins (32px) to give the interface a "premium" feel, preventing the density of enterprise data from feeling overwhelming. Use 24px gutters to allow the glassmorphism blur effects of adjacent cards to be clearly distinguished.

## Elevation & Depth

Depth is the primary communicator of hierarchy in this system. It is achieved through **Glassmorphism** and **Tonal Layering**:

1.  **Level 0 (Base):** Deep Navy (#0A192F) background.
2.  **Level 1 (Cards):** Deep Blue (#112240) with a subtle 1px border (#233554) and a 10% opacity white inner glow.
3.  **Level 2 (Modals/Overlays):** Translucent Deep Blue with a 20px backdrop-blur. 
4.  **Shadows:** Shadows are not black; they are ultra-diffused navy (#050C16) with a 20% opacity, creating a "lifting" effect rather than a "dropping" effect.

Interactive elements should use a subtle outer glow of Electric Blue (#4D96FF) when focused, simulating a light source emitting from the hardware.

## Shapes

The shape language balances approachability with technical precision. A standard **8px-12px corner radius** (Value 2) is applied to all primary containers, cards, and input fields. 

- Small components (Buttons, Chips) use 8px.
- Large containers (Dashboard Cards, Modals) use 12px.
- Status indicators (Live indicators) remain perfectly circular.

Borders should be kept thin (1px) to maintain the "premium, thin-stroke" aesthetic of the associated iconography.

## Components

### Buttons
Primary buttons use a solid Electric Blue fill with Soft White text. Secondary buttons utilize the "Ghost" style: a 1px Cyan border with Cyan text, featuring a subtle 5% Cyan fill on hover.

### Cards & Overlays
Apply a "Frosted Glass" effect. Use a linear gradient (Top-Left to Bottom-Right) from #112240 at 90% opacity to #112240 at 60% opacity. Add a 1px border of #233554.

### Inputs
Fields are dark-filled (#0A192F) with a subtle bottom-heavy shadow. On focus, the border transitions to Cyan with a 4px soft outer glow. Use thin-stroke icons (1.5px weight) for search and security padlocks.

### Biometric Indicators
Unique to this system: Use a "Scanning" component featuring a horizontal Cyan line gradient moving vertically across a low-opacity avatar placeholder.

### Chips & Tags
Use for status (e.g., "Authorized," "Flagged"). Chips should have a low-opacity background of the status color (e.g., 10% Cyan) and a high-opacity text and border (100% Cyan) to ensure they "pop" against the dark UI.

### Icons
Use 24px grid icons with a consistent 1.5px stroke weight. Avoid filled icons; stick to "Linear" styles to maintain the high-tech, blueprint-inspired aesthetic.