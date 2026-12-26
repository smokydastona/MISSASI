# Advanced camera features

`MISSASI.camera.surround.SurroundViewValidator` defines the minimum evidence boundary for a four-camera surround view: four distinct calibrated cameras and synchronized frames within a declared skew budget.

It does not stitch images, correct lens distortion, or access camera hardware. A production surround-view implementation must add calibration capture, distortion correction, frame synchronization, stitching, latency measurements, and failure behavior. A four-feed layout is not considered a bird's-eye view.
