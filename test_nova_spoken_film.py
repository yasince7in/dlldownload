import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from nova_spoken_film import speak_film

class SpokenFilmTest(unittest.TestCase):
    def test_timing(self):
        spec={"scenes":[{"dialogue":[{"character":"Riza","text":"Merhaba"}]},{"dialogue":[{"character":"Riza","text":"Nasılsın?"}]}]}
        def builder(*args,**kwargs):
            return {"duration":1.5,"cues":[{"file":"voice.wav","start":0.2}]}
        with TemporaryDirectory() as folder, patch("nova_spoken_film.duration",side_effect=[2,3,5]), patch("nova_spoken_film.mux") as mixer:
            speak_film(spec,["a.mp4","b.mp4"],"film.mp4",Path(folder)/"spoken.mp4",{},builder=builder,mixer=mixer)
            self.assertEqual([t["start"] for t in mixer.call_args.args[2]],[0.2,2.2])
        with TemporaryDirectory() as folder, patch("nova_spoken_film.duration",return_value=1):
            with self.assertRaises(ValueError):
                speak_film(spec,["a","b"],"film",Path(folder)/"spoken.mp4",{},builder=builder)
if __name__=="__main__": unittest.main()
