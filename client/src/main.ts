/**
 * A2UI Angular Starter - Main Entry Point
 *
 * This file bootstraps the Angular application with the A2UI configuration.
 * The app demonstrates the complete A2UI flow:
 * User Input → Transport → A2A Server → LLM Agent → A2UI Response → Dynamic Rendering
 */

import { bootstrapApplication } from '@angular/platform-browser';
import { appConfig } from './app/app.config';
import { App } from './app/app';

bootstrapApplication(App, appConfig).catch((err) => console.error(err));
