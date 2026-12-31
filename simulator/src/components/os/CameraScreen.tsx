import type { ReactElement } from "react";
import { StatusBadge } from "../primitives";
import { useSimulationState, dispatch } from "../../core/store";

export function CameraScreen(): ReactElement {
  const state = useSimulationState();

  return (
    <section className="camera-screen" aria-labelledby="camera-title">
      <h3>
        {state.os.camera.source === "rear"
          ? "Rear parking view"
          : state.os.camera.source === "front"
          ? "Front camera view"
          : "Camera overview"}
      </h3>
      <p className="camera-label">SIMULATED CAMERA FEED</p>
      <div className="camera-view">
        <span className="simulated-label">SIMULATED CAMERA FEED</span>
        <StatusBadge
          state={state.os.camera.status === "available" ? "success" : "error"}
          label={
            state.os.camera.status === "available"
              ? "Feed available"
              : "Feed unavailable"
          }
        />
        <div className="parking-grid" />
        <button
          onClick={() =>
            dispatch(
              state.os.camera.status === "failed" ? "camera.recover" : "camera.failure"
            )
          }
        >
          {state.os.camera.status === "failed"
            ? "Recover camera"
            : "Inject camera failure"}
        </button>
      </div>
    </section>
  );
}
