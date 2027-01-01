# Quiet Orbit

An original 96-second ambient instrumental composed for Codercraft: slow,
overlapping extended harmonies, soft detuned pads, and circular delay tails.
No vocals, beat, percussion, sampled recordings, or borrowed melody.

The composition and synthesis source is `packaging/author_ambient_music.py`.
It uses NumPy and ffmpeg at authoring time only. Neither is required to listen
in the app. The checked-in Ogg is decoded locally with miniaudio and looped as
continuous PCM, with gain ramps when playback starts, pauses, or changes volume.

Music is off until you choose Play music. Its volume and playback preference
are saved independently of UI sounds and reduced motion.
