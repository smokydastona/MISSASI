export type TrackId = string;
export type CameraId = string;

export interface RemoteMediaConfig {
  id: string;
  title: string;
  artist?: string;
  kind: "audio" | "camera";
  url: string;
  mimeType: string;
  simulatedHardwareId: string;
  loop: boolean;
  license?: string;
  attribution?: string;
  sourceUrl?: string;
}

export interface RemoteCameraConfig extends RemoteMediaConfig {
  cameraPosition: "front" | "rear";
  directStreamVerified?: boolean;
  nativeMp4Verified?: boolean;
}

export interface RemoteMedia extends RemoteMediaConfig {
  type: "audio" | "video";
  loop: boolean;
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
