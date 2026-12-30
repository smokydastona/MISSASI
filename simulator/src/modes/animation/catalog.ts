export function nextFrame(frame: number, frameCount: number, looping: boolean): number {
  if (!Number.isInteger(frame) || !Number.isInteger(frameCount) || frameCount <= 0) throw new RangeError("animation frame bounds are invalid");
  if (frame < 0 || frame >= frameCount) throw new RangeError("animation frame is outside the sequence");
  return frame + 1 < frameCount ? frame + 1 : looping ? 0 : frame;
}

export function animationFramePath(animationId: string, frame: number): string {
  if (!/^[a-z0-9-]+$/.test(animationId) || !Number.isInteger(frame) || frame < 0) throw new RangeError("invalid animation frame reference");
  return `${import.meta.env.BASE_URL}generated/assets/animations/${animationId}/frame-${frame.toString().padStart(2, "0")}.png`;
}
