import { Component } from 'react';
import type { ErrorInfo, ReactNode } from 'react';

export class ErrorBoundary extends Component<{children: ReactNode}, {failed: boolean}> {
  state = {failed: false};
  static getDerivedStateFromError() { return {failed: true}; }
  componentDidCatch(_error: Error, _info: ErrorInfo) {
    // Do not log component state, prompts, credentials, or outputs to the console.
  }
  render() {
    if (this.state.failed) return <main className="access-gate"><section className="panel form-panel" role="alert"><h1>DriftLab could not display this view</h1><p>Your stored evaluations remain on the server. Reload the application to reconnect.</p><button className="btn primary" onClick={() => window.location.reload()}>Reload application</button></section></main>;
    return this.props.children;
  }
}
