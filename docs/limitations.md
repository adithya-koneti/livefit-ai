# Known limitations

- Exercise recognition and rep counts use exercise-specific rules over a pretrained pose landmark model; they are not a trained form-classification model.
- 2D landmarks cannot fully assess 3D movement, joint loading, or every form concern.
- Results depend heavily on camera angle, lighting, occlusion, and clothing.
- Reliable custom form classification would require representative, consented workout examples labeled for exercise phase and specific form errors, followed by person-separated validation. The current heuristic approach cannot be made reliably diagnostic by simply fine-tuning the pose landmark model.
- MediaPipe and OpenCV behaviour varies by platform.
- Groq and Beyond Presence availability is external and configurable.
- When Groq is unavailable, coach chat uses a small local response based on the saved workout findings or general exercise guidance.
- Anonymous local sessions are not suitable for public deployment without authentication.
