import { api } from '@/lib/api';

export async function readStatusEventStream<T>(
  path: string,
  signal: AbortSignal,
  parse: (payload: unknown) => T,
  onStatus: (snapshot: T) => boolean | Promise<boolean>,
): Promise<void> {
  const connection = new AbortController();
  const abort = () => connection.abort();
  signal.addEventListener('abort', abort, { once: true });
  if (signal.aborted) abort();
  let timer = window.setTimeout(abort, 6000);
  let reader: ReadableStreamDefaultReader<Uint8Array> | undefined;
  try {
    const response = await api.get<ReadableStream<Uint8Array>>(
      path,
      { adapter: 'fetch', responseType: 'stream', signal: connection.signal },
    );
    if (!String(response.headers['content-type']).startsWith('text/event-stream')) {
      throw new Error('status_stream_unavailable');
    }
    reader = response.data.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    while (!connection.signal.aborted) {
      const { value, done } = await reader.read();
      if (done) return;
      window.clearTimeout(timer);
      timer = window.setTimeout(abort, 18000);
      buffer += decoder.decode(value, { stream: true });
      const frames = buffer.split('\n\n');
      buffer = frames.pop() ?? '';
      if (buffer.length > 65536) throw new Error('status_frame_too_large');
      for (const frame of frames) {
        if (!frame.startsWith('data: ')) continue;
        if (frame.length > 65536) throw new Error('status_frame_too_large');
        if (connection.signal.aborted || !await onStatus(parse(JSON.parse(frame.slice(6))))) return;
      }
    }
  } finally {
    window.clearTimeout(timer);
    signal.removeEventListener('abort', abort);
    abort();
    if (reader) {
      await reader.cancel().catch(() => {});
      reader.releaseLock();
    }
  }
}
