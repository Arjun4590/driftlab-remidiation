import { afterEach, describe, expect, it, vi } from 'vitest';
import { ApiError, request, waitForRun } from './api';
const response=(body:unknown,status=200)=>({ok:status<400,status,headers:new Headers({'x-request-id':'request-123'}),json:async()=>body});
afterEach(()=>{vi.unstubAllGlobals();vi.useRealTimers();});
describe('real API transport',()=>{
 it('propagates backend failures and request IDs without invented success',async()=>{vi.stubGlobal('fetch',vi.fn().mockResolvedValue(response({detail:'Inference unavailable'},503)));await expect(request('/runs',{method:'POST',body:'{}'})).rejects.toMatchObject({status:503,message:'Inference unavailable',requestId:'request-123'});});
 it('surfaces a network outage',async()=>{vi.stubGlobal('fetch',vi.fn().mockRejectedValue(new TypeError('Failed to fetch')));await expect(request('/runs')).rejects.toBeInstanceOf(ApiError);});
 it('requests reauthentication when the session expires',async()=>{const listener=vi.fn();window.addEventListener('driftlab-auth-required',listener);vi.stubGlobal('fetch',vi.fn().mockResolvedValue(response({detail:'Authentication required'},401)));await expect(request('/runs')).rejects.toMatchObject({status:401});expect(listener).toHaveBeenCalledOnce();window.removeEventListener('driftlab-auth-required',listener);});
 it('does not confuse timeout with a completed run',async()=>{vi.stubGlobal('fetch',vi.fn().mockRejectedValue(new DOMException('timeout','TimeoutError')));await expect(request('/runs')).rejects.toMatchObject({status:0,message:expect.stringContaining('Check the run status')});});
 it('waits for persisted completion before proceeding to analysis',async()=>{vi.useFakeTimers();const fetch=vi.fn().mockResolvedValueOnce(response({status:'pending'})).mockResolvedValueOnce(response({status:'running'})).mockResolvedValueOnce(response({status:'completed',id:'r1'}));vi.stubGlobal('fetch',fetch);const result=waitForRun('r1');await vi.advanceTimersByTimeAsync(2000);await expect(result).resolves.toMatchObject({id:'r1',status:'completed'});expect(fetch).toHaveBeenCalledTimes(3);});
 it('shows recorded job failures',async()=>{vi.stubGlobal('fetch',vi.fn().mockResolvedValue(response({status:'failed',error:'Backend stopped'})));await expect(waitForRun('r1')).rejects.toThrow('Backend stopped');});
});

it('adds submission keys and preserves a caller key for safe replay',async()=>{
 const fetch=vi.fn().mockResolvedValue(response({status:'pending',run_id:'r1'}));vi.stubGlobal('fetch',fetch);
 await request('/runs',{method:'POST',body:'{}'});
 const generated=new Headers(fetch.mock.calls[0][1].headers).get('Idempotency-Key');expect(generated).toMatch(/^[a-f0-9-]{36}$/);
 await request('/runs',{method:'POST',body:'{}',headers:{'Idempotency-Key':'stable-request-123'}});
 expect(new Headers(fetch.mock.calls[1][1].headers).get('Idempotency-Key')).toBe('stable-request-123');
});

it('preserves Headers objects and distinguishes deliberate cancellation',async()=>{
 const fetch=vi.fn().mockResolvedValue(response({status:'pending'}));vi.stubGlobal('fetch',fetch);
 await request('/runs',{method:'POST',body:'{}',headers:new Headers({'Idempotency-Key':'headers-instance-key'})});
 expect(new Headers(fetch.mock.calls[0][1].headers).get('Idempotency-Key')).toBe('headers-instance-key');
 const controller=new AbortController();controller.abort();fetch.mockRejectedValue(new DOMException('aborted','AbortError'));
 await expect(request('/runs',{signal:controller.signal})).rejects.toMatchObject({name:'AbortError',message:'Cancelled'});
});
