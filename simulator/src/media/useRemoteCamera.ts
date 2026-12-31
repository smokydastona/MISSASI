/* global HTMLVideoElement, HTMLDivElement, console */

import { useEffect, useCallback } from 'react';
import type React from 'react';
import type { SessionEvent } from '../core/types';
import type { RemoteCatalog } from './types';
import type { RemoteCameraConfig } from './catalog';

interface UseRemoteCameraProps {
  catalog: RemoteCatalog<RemoteCameraConfig>;
  cameraId: string | null;
  guidelinesEnabled: boolean;
  fullscreenEnabled: boolean;
  dispatch: (event: SessionEvent, payload?: Record<string, unknown>) => void;
  videoRef: React.RefObject<HTMLVideoElement | null>;
  containerRef: React.RefObject<HTMLDivElement | null>;
}

export function useRemoteCamera({ catalog, cameraId, guidelinesEnabled, fullscreenEnabled, dispatch, videoRef, containerRef }: UseRemoteCameraProps): void {
  const loadAndPlay = useCallback(async (): Promise<void> => {
    if (!cameraId) {
      const video = videoRef.current;
      if (video) {
        video.pause();
        video.src = '';
      }
      return;
    }

    const entry = catalog.byId.get(cameraId);
    if (!entry) return;

    const video = videoRef.current;
    if (!video) return;

    video.src = entry.url;
    video.preload = 'metadata';
    video.crossOrigin = 'anonymous';
    video.muted = true;
    video.playsInline = entry.cameraPosition === 'front';
    video.loop = entry.loop;

    const handleError = (): void => {
      dispatch({ type: 'camera.error', payload: { message: 'Video playback error', cameraId } });
    };
    const handleStalled = (): void => {
      dispatch({ type: 'camera.error', payload: { message: 'Network stalled', cameraId } });
    };
    const handleWaiting = (): void => {
      dispatch({ type: 'camera.buffering' });
    };
    const handleCanPlay = (): void => {
      dispatch({ type: 'camera.canplay', payload: { cameraId } });
    };
    const handleEnded = (): void => {
      dispatch({ type: 'camera.ended' });
    };

    video.addEventListener('error', handleError);
    video.addEventListener('stalled', handleStalled);
    video.addEventListener('waiting', handleWaiting);
    video.addEventListener('canplay', handleCanPlay);
    video.addEventListener('ended', handleEnded);

    try {
      await video.load();
      await video.play();
    } catch {
      dispatch({ type: 'camera.error', payload: { message: 'Autoplay blocked by browser', cameraId } });
    }
  }, [catalog, cameraId, dispatch, videoRef]);

  useEffect(() => {
    const video = videoRef.current;
    loadAndPlay().catch((error: unknown) => {
      console.error('Remote camera load failed', error);
    });

    return () => {
      if (video) {
        video.pause();
        video.src = '';
      }
    };
  }, [loadAndPlay, cameraId, videoRef]);

  // Toggle parking guidelines via CSS class on container
  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;
    if (guidelinesEnabled) {
      container.classList.add('camera-guidelines');
    } else {
      container.classList.remove('camera-guidelines');
    }
  }, [guidelinesEnabled, containerRef]);

  // Toggle fullscreen on container
  useEffect(() => {
    const container = containerRef.current;
    const targetFullscreen = fullscreenEnabled;
    if (!container) return;
    const toggleFullscreen = async (): Promise<void> => {
      if (targetFullscreen && !document.fullscreenElement) {
        await container.requestFullscreen();
      } else if (!targetFullscreen && document.fullscreenElement === container) {
        await document.exitFullscreen();
      }
    };
    toggleFullscreen();
  }, [fullscreenEnabled, containerRef]);
}
