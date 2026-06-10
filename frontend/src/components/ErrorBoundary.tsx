"use client";

import React from "react";

interface Props {
  children: React.ReactNode;
  fallback?: (error: Error, reset: () => void) => React.ReactNode;
  label?: string;
}

interface State {
  error: Error | null;
}

export class ErrorBoundary extends React.Component<Props, State> {
  state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    if (process.env.NODE_ENV !== "production") {
      console.error(`[ErrorBoundary${this.props.label ? `:${this.props.label}` : ""}]`, error, info);
    }
  }

  private reset = () => this.setState({ error: null });

  render() {
    const { error } = this.state;
    if (!error) return this.props.children;

    if (this.props.fallback) return this.props.fallback(error, this.reset);

    return (
      <div className="w-full p-6 bg-red-50 dark:bg-red-950/40 border border-red-200 dark:border-red-900 rounded-lg">
        <div className="flex items-start gap-3">
          <div className="text-2xl" aria-hidden="true">⚠️</div>
          <div className="flex-1">
            <h3 className="font-semibold text-red-800 dark:text-red-200">
              {this.props.label ? `${this.props.label} crashed` : "Something went wrong"}
            </h3>
            <p className="text-sm text-red-700 dark:text-red-300 mt-1 break-words">
              {error.message || "An unexpected rendering error occurred."}
            </p>
            <button
              type="button"
              onClick={this.reset}
              className="mt-3 px-3 py-1.5 text-xs font-semibold rounded-md bg-red-600 text-white hover:bg-red-700"
            >
              Try again
            </button>
          </div>
        </div>
      </div>
    );
  }
}
