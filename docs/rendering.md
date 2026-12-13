# Local rendering workflow

Nova currently plans scenes and assembles existing video clips. It does not generate footage.

1. Open index.html and export the scene plan.
2. Render each scene with a model or editor of your choice, using consistent references.
3. Install FFmpeg with libx264 support.
4. Run `python render.py --output movie.mp4 scene1.mp4 scene2.mp4`.

The assembler normalizes clips to 1280x720, 30 fps and H.264, preserving aspect ratio with padding. This first version deliberately removes audio; voice synchronization is not implemented. Existing output files are not overwritten. No remote service is called.
