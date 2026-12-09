"""Render a private timeline with aspect-safe video and a continuous soundtrack.
Usage: python render_pipeline.py manifest.json output.mp4 --music instrumental.wav
Regions are bounding rectangles in display coordinates; FFmpeg honors rotation metadata.
"""
import argparse, json, math, pathlib, subprocess, tempfile
FPS = 24

def ffmpeg(args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-filter_threads", "1", "-filter_complex_threads", "1"] + args,
                   check=True)

def render(jobs, output, music):
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        segments = []
        for i, j in enumerate(jobs):
            out = root / f"{i:04}.mp4"
            duration = math.ceil(float(j["dur"]) * FPS) / FPS
            common = ["-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
                      "-pix_fmt", "yuv420p", "-r", str(FPS), "-an",
                      "-t", str(duration), str(out)]
            if j["kind"] == "video":
                x,y,w,h = j["reg"]
                args = ["-loop","1","-framerate",str(FPS),"-i",j["still"],"-i",j["v"],
                        "-filter_complex",
                        f"[0:v]format=yuv420p[bg];[1:v]fps={FPS},scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x203e45,format=yuv420p[v];[bg][v]overlay={x}:{y}:eof_action=repeat[out]",
                        "-map","[out]"]
            else:
                args = (["-i",j["transition"]] if "transition" in j else
                        ["-loop","1","-framerate",str(FPS),"-i",j["still"]])
                args += ["-map","0:v"]
            ffmpeg(args + common)
            segments.append(out)
        concat = root / "concat.txt"
        concat.write_text("".join(f"file '{p.resolve()}'\n" for p in segments))
        silent = root / "silent.mp4"
        ffmpeg(["-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)])
        duration = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(silent)]))
        ffmpeg(["-i",str(silent),"-stream_loop","-1","-i",str(music),
                "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","160k",
                "-af",f"afade=t=in:d=2,afade=t=out:st={max(0,duration-4)}:d=4",
                "-t",str(duration),"-movflags","+faststart",str(output)])
if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("manifest"); p.add_argument("output"); p.add_argument("--music",required=True)
    a=p.parse_args()
    render(json.loads(pathlib.Path(a.manifest).read_text())["timeline"],a.output,a.music)
