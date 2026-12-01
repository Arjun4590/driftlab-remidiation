import { render, screen } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { ErrorBoundary } from './ErrorBoundary';

it('shows a recoverable view error without exposing exception details',()=>{
 const consoleError=vi.spyOn(console,'error').mockImplementation(()=>{});
 function Broken():never {throw new Error('private-prompt-and-internal-path');}
 try {
  render(<ErrorBoundary><Broken/></ErrorBoundary>);
  expect(screen.getByRole('alert').textContent).toContain('stored evaluations remain on the server');
  expect(screen.queryByText('private-prompt-and-internal-path')).toBeNull();
  expect(screen.getByRole('button',{name:'Reload application'})).toBeTruthy();
 } finally {consoleError.mockRestore();}
});
