/**
 * A2UI Angular Starter - Root App Component
 *
 * This is the main application component that orchestrates the A2UI demo flow:
 *
 * 1. **User Input**: Captures user queries via a form
 * 2. **Transport**: Sends requests to the Python agent via the A2UIClient service
 * 3. **Rendering**: Displays A2UI surfaces returned by the agent
 *
 * The component uses Angular's signal-based reactivity for state management
 * and integrates with the A2UI MessageProcessor for surface rendering.
 */

import { Component, inject, signal } from '@angular/core';
import { MessageProcessor, Surface } from '@a2ui/angular';
import { A2UIClient } from './core/services/a2ui-client.service';

@Component({
  selector: 'app-root',
  templateUrl: './app.html',
  styleUrl: './app.css',
  imports: [Surface],
})
export class App {
  /** A2UI client service for communicating with the agent backend */
  protected client = inject(A2UIClient);

  /** Message processor that manages A2UI surfaces and data models */
  protected processor = inject(MessageProcessor);

  /** Tracks whether data has been loaded (surfaces exist) */
  protected hasData = signal(false);

  /** Current index for rotating loading messages */
  protected loadingTextIndex = signal(0);

  /** Loading messages shown during agent processing */
  protected loadingTextLines = [
    'Connecting to agent...',
    'Processing your request...',
    'Generating UI components...',
    'Almost ready...',
  ];

  /** Interval handle for loading animation */
  private loadingInterval: number | undefined;

  /**
   * Handles form submission - sends user query to the agent
   * and processes the A2UI response for rendering.
   */
  protected async handleSubmit(event: SubmitEvent) {
    event.preventDefault();

    if (!(event.target instanceof HTMLFormElement)) {
      return;
    }

    const data = new FormData(event.target);
    const query = data.get('query') as string;

    if (query?.trim()) {
      this.startLoadingAnimation();

      try {
        await this.client.sendMessage(query);
        this.hasData.set(true);
      } catch (error) {
        console.error('Failed to send message:', error);
      } finally {
        this.stopLoadingAnimation();
      }
    }
  }

  /**
   * Resets the application to the initial input state.
   * Clears all surfaces and allows entering a new query.
   */
  protected resetToInput() {
    this.processor.clearSurfaces();
    this.hasData.set(false);
  }

  /** Starts the loading text rotation animation */
  private startLoadingAnimation() {
    this.loadingTextIndex.set(0);

    this.loadingInterval = window.setInterval(() => {
      this.loadingTextIndex.update((prev: number) => (prev + 1) % this.loadingTextLines.length);
    }, 2000);
  }

  /** Stops the loading animation and cleans up interval */
  private stopLoadingAnimation() {
    if (this.loadingInterval) {
      clearInterval(this.loadingInterval);
      this.loadingInterval = undefined;
    }
  }
}
