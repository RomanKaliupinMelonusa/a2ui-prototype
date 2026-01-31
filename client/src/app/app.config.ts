/**
 * A2UI Angular Starter - Application Configuration
 *
 * This file configures the Angular application with A2UI support:
 *
 * 1. **Zoneless Change Detection**: Uses Angular's modern signal-based reactivity
 * 2. **A2UI Provider**: Configures the component catalog and theme
 *
 * The `provideA2UI()` function registers:
 * - Component Catalog: Maps A2UI component types to Angular components
 * - Theme: CSS class mappings for styling components
 * - MessageProcessor: Service for processing A2UI protocol messages
 */

import { ApplicationConfig, provideZonelessChangeDetection } from '@angular/core';
import { Catalog, DEFAULT_CATALOG, provideA2UI } from '@a2ui/angular';
import { theme } from './a2ui/theme/theme';
import { extendedCatalog } from './a2ui/catalog';

export const appConfig: ApplicationConfig = {
  providers: [
    // Use zoneless change detection for better performance
    provideZonelessChangeDetection(),

    // Configure A2UI with catalog and theme
    provideA2UI({
      // Merge default catalog with any custom component extensions
      catalog: { ...DEFAULT_CATALOG, ...extendedCatalog } as Catalog,
      // Apply custom theme styling
      theme: theme,
    }),
  ],
};
