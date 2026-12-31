export type TrackId = string;
export type CameraId = string;

export interface RemoteMediaState {
  selectedTrackId: TrackId | null;
  shuffleEnabled: boolean;
  repeatMode: "off" | "track" | "playlist";
  volume: number;
  playbackStatus: "idle" | "playing" | "paused" | "buffering" | "stalled" | "error" | "ended";
  mediaError: string | null;
  bufferingStatus: "idle" | "buffering" | "stalled" | "error" | "completed";
  loadingStatus: "idle" | "loading" | "error";
}

export interface RemoteCameraState {
  selectedCameraId: CameraId | null;
  guidelinesEnabled: boolean;
  fullscreenEnabled: boolean;
  playbackStatus: "idle" | "playing" | "paused" | "buffering" | "stalled" | "error" | "ended";
  mediaError: string | null;
  bufferingStatus: "idle" | "buffering" | "stalled" | "error" | "completed";
  loadingStatus: "idle" | "loading" | "error";
}

export interface RemoteCatalog<T extends { id: string }> {
  items: T[];
  byId: Map<string, T>;
}

export function buildCatalog<T extends { id: string }>(items: T[]): RemoteCatalog<T> {
  return {
    items,
    byId: new Map(items.map((item) => [item.id, item])),
  };
}
