/* global HTMLAudioElement, HTMLInputElement */

import type { ReactElement } from "react";
import { useState, useEffect, useRef, useMemo } from "react"
import type React from "react";
import { StatusBadge } from "../primitives";
import { useSimulationState, dispatch } from "../../core/store";
import { loadSimulatorMediaManifest } from "../../adapters/media-manifest";
import { buildCatalog } from "../../media/catalog";
import type { RemoteMediaConfig } from "../../media/catalog";
import { useRemoteAudio } from "../../media/useRemoteAudio";
import { SassyAvatar } from "../SassyAvatar";

export function MediaScreen(): ReactElement {
  const state = useSimulationState();
  const [manifest, setManifest] = useState<RemoteMediaConfig[] | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const audioRef = useRef<HTMLAudioElement | null>(null);

  useEffect(() => {
    loadSimulatorMediaManifest()
      .then((mediaManifest) => {
        const audioTracks = mediaManifest.tracks.filter((track) => track.kind === "audio");
        setManifest(audioTracks);
        setLoading(false);
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : "Failed to load media manifest");
        setLoading(false);
      });
  }, []);

  const catalog = useMemo(() => buildCatalog(manifest ?? []), [manifest]);
  const selectedEntry = state.media.trackId ? catalog.byId.get(state.media.trackId) : null;

  useEffect(() => {
    const audio = audioRef.current;
    if (!audio || !state.media.trackId) return;
    const updateTime = (): void => setCurrentTime(audio.currentTime);
    const updateDuration = (): void => setDuration(Number.isFinite(audio.duration) ? audio.duration : 0);
    audio.addEventListener("timeupdate", updateTime);
    audio.addEventListener("loadedmetadata", updateDuration);

    if (state.media.playing) {
      audio.play().catch(() => {
        dispatch({ type: "media.error", payload: { message: "Autoplay blocked by browser", trackId: state.media.trackId } });
      });
    } else {
      audio.pause();
    }
    audio.volume = Math.max(0, Math.min(1, state.controls.volume / 100));
    return () => {
      audio.removeEventListener("timeupdate", updateTime);
      audio.removeEventListener("loadedmetadata", updateDuration);
    };
  }, [state.media.playing, state.media.trackId, state.controls.volume]);

  useRemoteAudio({
    catalog,
    trackId: state.media.trackId,
    volume: state.controls.volume / 100,
    repeatMode: state.media.repeatMode,
    dispatch,
    audioRef,
  });

  const handleSeek = (event: React.ChangeEvent<HTMLInputElement>): void => {
    const audio = audioRef.current;
    if (!audio) return;
    const seconds = parseFloat(event.target.value);
    if (Number.isFinite(seconds)) {
      audio.currentTime = seconds;
      dispatch({ type: "media.seek", payload: { currentTime: seconds } });
    }
  };

  const handleVolume = (event: React.ChangeEvent<HTMLInputElement>): void => {
    const value = parseInt(event.target.value, 10);
    dispatch({ type: "media.volume", payload: { value } });
  };

  if (loading) {
    return (
      <section className="media-screen" aria-labelledby="media-title">
        <h3 id="media-title">Media</h3>
        <p>Loading remote media manifest…</p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="media-screen" aria-labelledby="media-title">
        <h3 id="media-title">Media</h3>
        <StatusBadge state="error" label={error} />
        <p>Check the browser console for remote-media errors.</p>
      </section>
    );
  }

  return (
    <section className="media-screen" aria-labelledby="media-title">
      <div className="media-character-presentation">
        <SassyAvatar mood={state.media.playing ? "happy" : "listening"} size="large" />
        <span>Signature headphone costume</span>
      </div>
      <h3 id="media-title">
        {state.media.playing
          ? selectedEntry
            ? `Playing ${selectedEntry.title}`
            : "Playing remote media"
          : "Media paused"}
      </h3>
      <p>Remote media loaded on demand. Each track streams from its external source.</p>

      {selectedEntry && (
        <div className="media-player">
          <audio
            ref={audioRef}
            src={selectedEntry.url}
            preload="metadata"
            loop={state.media.repeatMode === "track"}
          />
          <div className="media-controls">
            <button
              onClick={() =>
                dispatch(state.media.playing ? "media.pause" : "media.play")
              }
            >
              {state.media.playing ? "Pause" : "Play"}
            </button>
            <button onClick={() => dispatch("media.previous")}>Previous</button>
            <button onClick={() => dispatch("media.next")}>Next</button>
            <button onClick={() => dispatch("media.shuffle")}>
              {state.media.shuffleEnabled ? "Shuffle: on" : "Shuffle: off"}
            </button>
            <button onClick={() => dispatch("media.repeat")}>
              Repeat: {state.media.repeatMode}
            </button>
          </div>
          <div className="media-seek">
            <input
              type="range"
              min="0"
              step="any"
              max={duration || 0}
              value={Math.min(currentTime, duration || currentTime)}
              onChange={handleSeek}
              disabled={!selectedEntry || duration === 0}
            />
          </div>
          <div className="media-volume">
            <label>Volume</label>
            <input
              type="range"
              min="0"
              max="100"
              value={state.controls.volume}
              onChange={handleVolume}
            />
          </div>
        </div>
      )}

      <div className="media-track-list">
        {manifest?.map((track) => (
          <button
            key={track.id}
            className={state.media.trackId === track.id ? "selected" : ""}
            onClick={() =>
              dispatch("media.select", { trackId: track.id, track: parseInt(track.id.replace(/[^0-9]/g, ""), 10) - 1 })
            }
          >
            {track.title} — {track.artist}
          </button>
        ))}
      </div>

      <div className="media-attribution">
        <p>
          {state.media.trackId ? selectedEntry?.attribution : "No track selected"} —{" "}
          {state.media.trackId ? selectedEntry?.license : ""}
        </p>
      </div>
    </section>
  );
}
