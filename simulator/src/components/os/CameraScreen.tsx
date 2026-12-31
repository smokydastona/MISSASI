/* global HTMLVideoElement, HTMLDivElement */

import type { ReactElement } from "react";
import { useState, useEffect, useRef, useMemo } from "react"
import type React from "react";
import { StatusBadge } from "../primitives";
import { SassyAvatar } from "../SassyAvatar";
import { useSimulationState, dispatch } from "../../core/store";
import { loadSimulatorMediaManifest } from "../../adapters/media-manifest";
import { buildCatalog } from "../../media/catalog";
import type { RemoteCameraConfig } from "../../media/catalog";
import { useRemoteCamera } from "../../media/useRemoteCamera";

export function CameraScreen(): ReactElement {
  const state = useSimulationState();
  const [manifest, setManifest] = useState<RemoteCameraConfig[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    loadSimulatorMediaManifest()
      .then((mediaManifest) => {
        setManifest(mediaManifest.cameraFeeds);
        setLoading(false);
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : "Failed to load camera manifest");
        setLoading(false);
      });
  }, []);

  const catalog = useMemo(() => buildCatalog(manifest ?? []), [manifest]);
  const selectedEntry = state.os.camera.trackId ? catalog.byId.get(state.os.camera.trackId) : null;

  useRemoteCamera({
    catalog,
    cameraId: state.os.camera.trackId,
    guidelinesEnabled: state.os.camera.guidelinesEnabled,
    fullscreenEnabled: state.os.camera.fullscreenEnabled,
    dispatch,
    videoRef,
    containerRef,
  });

  useEffect(() => {
    const video = videoRef.current;
    if (!video || !state.os.camera.trackId) return;

    if (state.os.camera.status === "available" && !state.os.camera.bufferingStatus) {
      video.play().catch(() => {
        dispatch({ type: "camera.error", payload: { message: "Autoplay blocked by browser", cameraId: state.os.camera.trackId } });
      });
    } else {
      video.pause();
    }
  }, [state.os.camera.trackId, state.os.camera.status, state.os.camera.bufferingStatus]);

  if (loading) {
    return (
      <section className="camera-screen" aria-labelledby="camera-title">
        <h3 id="camera-title">Camera</h3>
        <p>Loading remote camera manifest…</p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="camera-screen" aria-labelledby="camera-title">
        <h3 id="camera-title">Camera</h3>
        <StatusBadge state="error" label={error} />
        <p>Check the browser console for remote-media errors.</p>
      </section>
    );
  }

  return (
    <section className="camera-screen" aria-labelledby="camera-title">
      <h3 id="camera-title">
        {state.os.camera.source === "rear"
          ? "Rear parking view"
          : state.os.camera.source === "front"
          ? "Front camera view"
          : "Camera overview"}
      </h3>
      <p className="camera-label">SIMULATED CAMERA FEED</p>
      <div className="camera-view" ref={containerRef}>
        <div className={`camera-surface ${state.os.camera.guidelinesEnabled ? "camera-guidelines" : ""}`}>
          {selectedEntry ? (
            <>
              <video
                ref={videoRef}
                src={selectedEntry.url}
                preload="metadata"
                muted
                playsInline
                loop={selectedEntry.loop}
                className="camera-feed"
              />
              <span className="simulated-label">SIMULATED CAMERA FEED</span>
              <span className="camera-attribution">
                {selectedEntry.title} — {selectedEntry.license} · {selectedEntry.sourceUrl}
              </span>
            </>
          ) : (
            <>
              <span className="simulated-label">SIMULATED CAMERA FEED</span>
              <div className="parking-grid" />
            </>
          )}
        </div>
        <StatusBadge
          state={state.os.camera.status === "available" ? "success" : "error"}
          label={
            state.os.camera.status === "available"
              ? "Feed available"
              : "Feed unavailable"
          }
        />
        <div className="camera-controls">
          <button
            onClick={() =>
              dispatch(
                state.os.camera.source === "rear"
                  ? { type: "camera.select", payload: { source: "front", trackId: manifest?.[0]?.id ?? null } }
                  : { type: "camera.select", payload: { source: "rear", trackId: manifest?.[0]?.id ?? null } }
              )
            }
          >
            {state.os.camera.source === "rear" ? "Switch to front camera" : "Switch to rear camera"}
          </button>
          <button onClick={() => dispatch("camera.guidelines")}>
            {state.os.camera.guidelinesEnabled ? "Hide parking guidelines" : "Show parking guidelines"}
          </button>
          <button onClick={() => dispatch("camera.fullscreen")}>
            {state.os.camera.fullscreenEnabled ? "Exit fullscreen" : "Enter fullscreen"}
          </button>
          <button
            onClick={() =>
              dispatch(
                state.os.camera.status === "failed" ? "camera.recover" : "camera.failure"
              )
            }
          >
            {state.os.camera.status === "failed" ? "Recover camera" : "Inject camera failure"}
          </button>
        </div>
        <div className="mascot-corner" aria-hidden="true">
          <SassyAvatar mood="listening" size="mini" />
        </div>
      </div>
    </section>
  );
}
