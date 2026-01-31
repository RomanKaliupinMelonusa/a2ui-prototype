/**
 * A2UI Client Service
 *
 * This service handles communication between the Angular frontend and the
 * Python agent backend. It implements the A2UI transport layer:
 *
 * 1. **Request Handling**: Sends user messages to the A2A server endpoint
 * 2. **Response Parsing**: Extracts A2UI messages from the A2A response
 * 3. **Event Subscription**: Listens for UI action events (button clicks, etc.)
 * 4. **Surface Management**: Coordinates with MessageProcessor for rendering
 *
 * The service maintains a loading state signal for UI feedback and automatically
 * subscribes to MessageProcessor events to handle button actions.
 */

import { inject, Injectable, signal } from '@angular/core';
import { A2DataPayload, DispatchedEvent, MessageProcessor } from '@a2ui/angular';
import { Types } from '@a2ui/lit/0.8';

/** A2A JSON-RPC request structure */
interface A2ARequest {
  jsonrpc: '2.0';
  method: string;
  id: string;
  params: {
    message: {
      messageId: string;
      role: 'user';
      parts: Array<{ kind: 'text'; text: string } | { kind: 'data'; data: unknown }>;
      extensions?: string[];
    };
  };
}

/** A2A JSON-RPC response structure */
interface A2AResponse {
  jsonrpc: '2.0';
  id: string;
  result?: {
    kind: 'message' | 'task';
    parts?: Array<{ kind: string; text?: string; data?: unknown }>;
    status?: {
      message?: {
        parts?: Array<{ kind: string; text?: string; data?: unknown }>;
      };
    };
    artifacts?: Array<{ parts: Array<{ kind: string; text?: string; data?: unknown }> }>;
  };
  error?: {
    code: number;
    message: string;
    data?: unknown;
  };
}

@Injectable({ providedIn: 'root' })
export class A2UIClient {
  /** MessageProcessor instance for handling A2UI messages */
  private processor = inject(MessageProcessor);

  /** Loading state - true while waiting for agent response */
  readonly isLoading = signal(false);

  /** Request counter for JSON-RPC IDs */
  private requestId = 0;

  constructor() {
    // Subscribe to events from UI components (button clicks, form submissions)
    // These events are triggered by user interactions with A2UI components
    this.processor.events.subscribe(async (event: DispatchedEvent) => {
      try {
        // Send the action event to the agent and process the response
        const messages = await this.sendMessage(event.message);
        event.completion.next(messages);
        event.completion.complete();
      } catch (err) {
        event.completion.error(err);
      }
    });
  }

  /**
   * Sends a message to the A2A agent backend and processes the response.
   *
   * @param request - Either a string query or an A2UI client event message
   * @returns Promise resolving to the server-to-client messages
   */
  async sendMessage(request: Types.A2UIClientEventMessage | string): Promise<Types.ServerToClientMessage[]> {
    let messages: Types.ServerToClientMessage[];

    try {
      this.isLoading.set(true);
      const response = await this.sendToAgent(request);
      messages = response;
    } catch (err) {
      console.error('A2UI Client Error:', err);
      throw err;
    } finally {
      this.isLoading.set(false);
    }

    // Clear existing surfaces and render new ones
    this.processor.clearSurfaces();
    this.processor.processMessages(messages);

    return messages;
  }

  /**
   * Sends the request to the A2A endpoint and parses the response.
   *
   * The A2A protocol uses JSON-RPC 2.0 format. Responses contain "parts" where each part can be:
   * - kind: "text" - Plain text response (ignored for UI rendering)
   * - kind: "data" - A2UI protocol message (used for rendering)
   */
  private async sendToAgent(
    message: Types.A2UIClientEventMessage | string,
  ): Promise<Types.ServerToClientMessage[]> {
    // Generate unique IDs for this request
    const requestId = String(++this.requestId);
    const messageId = `msg-${Date.now()}-${requestId}`;

    // Build the message parts
    const parts: Array<{ kind: 'text'; text: string } | { kind: 'data'; data: unknown }> = [];

    if (typeof message === 'string') {
      parts.push({ kind: 'text', text: message });
    } else {
      // For A2UI events, send as data part
      parts.push({ kind: 'data', data: message });
    }

    // Build JSON-RPC request
    const request: A2ARequest = {
      jsonrpc: '2.0',
      method: 'message/send',
      id: requestId,
      params: {
        message: {
          messageId,
          role: 'user',
          parts,
          extensions: ['https://a2ui.org/a2a-extension/a2ui/v0.8'],
        },
      },
    };

    const response = await fetch('/a2a', {
      body: JSON.stringify(request),
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    const data = (await response.json()) as A2AResponse;

    // Check for JSON-RPC error
    if (data.error) {
      throw new Error(data.error.message || 'Agent error');
    }

    if (!data.result) {
      throw new Error('No result in response');
    }

    // Extract parts from response (handles both message and task responses)
    const responseParts: Array<{ kind: string; text?: string; data?: unknown }> = [];

    if (data.result.kind === 'task') {
      // Task response - get parts from status message and artifacts
      if (data.result.status?.message?.parts) {
        responseParts.push(...data.result.status.message.parts);
      }
      if (data.result.artifacts) {
        for (const artifact of data.result.artifacts) {
          responseParts.push(...artifact.parts);
        }
      }
    } else if (data.result.parts) {
      // Direct message response
      responseParts.push(...data.result.parts);
    }

    // Extract A2UI messages from parts
    const messages: Types.ServerToClientMessage[] = [];
    for (const part of responseParts) {
      if (part.kind === 'data' && part.data) {
        messages.push(part.data as Types.ServerToClientMessage);
      }
    }

    return messages;
  }
}
