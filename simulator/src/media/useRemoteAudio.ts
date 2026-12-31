/* global HTMLAudioElement */

import { useEffect, useCallback } from 'react';
import type React from 'react';
import type { SessionEvent } from '../core/types';
import type { RemoteCatalog } from './types';
import type { RemoteMediaConfig } from './catalog';

interface UseRemoteAudioProps {
  catalog: RemoteCatalog<RemoteMediaConfig>;
  trackId: string | null;
  volume: number;
  repeatMode: 'off' | 'track' | 'playlist';
  dispatch: (event: SessionEvent, payload?: Record<string, unknown>) => void;
  audioRef: React.RefObject<HTMLAudioElement | null>;
}

export function useRemoteAudio({ catalog, trackId, volume, repeatMode, dispatch, audioRef }: UseRemoteAudioProps): void {
  const loadAndPlay = useCallback(async (): Promise<void> => {
    if (!trackId) {
      const audio = audioRef.current;
      if (audio) {
        audio.pause();
        audio.src = '';
      }
      return;
    }

    const entry = catalog.byId.get(trackId);
    if (!entry) return;

    const audio = audioRef.current;
    if (!audio) return;

    audio.src = entry.url;
    audio.preload = 'metadata';
    audio.crossOrigin = 'anonymous';
    audio.loop = entry.loop || repeatMode === 'track';
    audio.volume = Math.max(0, Math.min(1, volume));

    const handleError = (): void => {
      dispatch({ type: 'media.error', payload: { message: 'Audio playback error', trackId } });
    };
    const handleStalled = (): void => {
      dispatch({ type: 'media.error', payload: { message: 'Network stalled', trackId } });
    };
    const handleWaiting = (): void => {
      dispatch({ type: 'media.buffering' });
    };
    const handleCanPlay = (): void => {
      dispatch({ type: 'media.canplay', payload: { trackId } });
    };
    const handleEnded = (): void => {
      dispatch({ type: 'media.ended' });
    };

    audio.addEventListener('error', handleError);
    audio.addEventListener('stalled', handleStalled);
    audio.addEventListener('waiting', handleWaiting);
    audio.addEventListener('canplay', handleCanPlay);
    audio.addEventListener('ended', handleEnded);

    try {
      await audio.load();
      await audio.play();
    } catch {
      dispatch({ type: 'media.error', payload: { message: 'Autoplay blocked by browser', trackId } });
    }
  }, [catalog, trackId, volume, repeatMode, dispatch, audioRef]);

  useEffect(() => {
    const audio = audioRef.current;
    loadAndPlay().catch(() => {
      dispatch({ type: 'media.error', payload: { message: 'Remote audio load failed', trackId } });
    });

    return () => {
      if (audio) {
        audio.pause();
        audio.src = '';
      }
    };
  }, [loadAndPlay, trackId, audioRef, dispatch]);

  useEffect(() => {
    const audio = audioRef.current;
    if (audio && trackId) {
      audio.volume = Math.max(0, Math.min(1, volume));
    }
  }, [volume, trackId, audioRef]);

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;
    audio.loop = repeatMode === 'track' || entryLoop(catalog, trackId);
  }, [repeatMode, catalog, trackId, audioRef]);
}

function entryLoop(catalog: RemoteCatalog<RemoteMediaConfig>, trackId: string | null): boolean {
  if (!trackId) return false;
  const entry = catalog.byId.get(trackId);
  return Boolean(entry?.loop);
}
