
import os
from moviepy.editor import *
from PIL import Image, ImageDraw
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def topic_agent(niche="宠物带货"):
    prompt = f"""
    给我3个适合抖音的高转化短视频选题，领域：{niche}
    要求：有情绪冲突+强钩子
    """
    res = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return res.choices[0].message.content

def script_agent(topic):
    prompt = f"""
    根据这个选题写一个短视频脚本：
    {topic}
    结构：开头钩子+冲突+解决+转化，150字内
    """
    res = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return res.choices[0].message.content

def storyboard_agent(script):
    prompt = f"""
    把下面脚本拆成5个镜头，每个镜头一句话：
    {script}
    """
    res = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return res.choices[0].message.content.split("\n")

def create_image(text, index):
    img = Image.new('RGB', (720, 1280), color=(0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.text((50, 600), text[:20], fill=(255, 255, 255))
    path = f"frame_{index}.png"
    img.save(path)
    return path

def video_agent(storyboard):
    clips = []
    for i, line in enumerate(storyboard):
        if not line.strip():
            continue
        img_path = create_image(line, i)
        clip = ImageClip(img_path).set_duration(2)
        clips.append(clip)
    video = concatenate_videoclips(clips, method="compose")
    video.write_videofile("output.mp4", fps=24)

def run_pipeline():
    topics = topic_agent()
    first_topic = topics.split("\n")[0]
    script = script_agent(first_topic)
    storyboard = storyboard_agent(script)
    video_agent(storyboard)
    print("完成，输出 output.mp4")

if __name__ == "__main__":
    run_pipeline()
