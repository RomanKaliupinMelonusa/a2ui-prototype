/**
 * A2UI Custom Component Catalog
 *
 * This file defines custom A2UI components that extend or override the default catalog.
 *
 * The catalog maps component type names (from A2UI protocol messages) to Angular
 * component classes. When the renderer encounters a component type, it looks up
 * the corresponding Angular component in this catalog.
 *
 * ## How to Add Custom Components
 *
 * 1. Create a new Angular component that extends `DynamicComponent`
 * 2. Implement the component's rendering logic
 * 3. Add the component to `extendedCatalog` with a unique type name
 *
 * Example:
 * ```typescript
 * import { Component } from '@angular/core';
 * import { DynamicComponent } from '@a2ui/angular';
 *
 * @Component({
 *   selector: 'custom-chart',
 *   template: `<div>My Chart: {{ componentSpec }}</div>`,
 * })
 * export class CustomChart extends DynamicComponent {}
 *
 * // In this file:
 * export const extendedCatalog: Partial<Catalog> = {
 *   Chart: () => CustomChart,
 * };
 * ```
 */

import { Catalog } from '@a2ui/angular';

/**
 * Extended catalog with custom component implementations.
 *
 * Components added here will be merged with DEFAULT_CATALOG in app.config.ts.
 * If you use the same key as a default component, it will override the default.
 */
export const extendedCatalog: Partial<Catalog> = {
  // Add your custom components here:
  // Chart: () => CustomChart,
  // CustomCard: () => MyCustomCard,
};
