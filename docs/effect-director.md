# Local Foley planning

Place licensed or original WAV assets in a local directory using the names rain.wav, wind.wav, traffic.wav, footsteps.wav, door.wav, thunder.wav, crowd.wav, phone.wav.

Call effect_director.plan(scenes, library) with visual descriptions and measured scene durations in seconds. The returned list can be assigned to the trusted project's effects setting before final postproduction.

This is a keyword-based suggestion system, not acoustic generation or visual event recognition. Timing is near the start of each scene, not synchronized to detected actions. Missing assets are skipped. Review suggestions manually; negation and context are not understood. Maximum 32 effects per mix. No sound assets are distributed.
