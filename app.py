
# Import the libraries
import os
import sys
import io
import requests
import streamlit as st
import imageio_ffmpeg

from google import genai
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
import subprocess
import tempfile
import textwrap


# Page configuration
st.set_page_config(
    page_title="AI Content Studio",
    page_icon="🎨",
    layout="centered"
)

st.title("🎨 AI Content Studio")
st.write("Create AI-powered captions, posters and promotional videos.")


# Read the local secrets file
secrets_path = Path(__file__).resolve().parent / ".streamlit" / "secrets.toml"


# Import TOML library based on Python version
if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib


# Read configuration with exception handling
try:
    with secrets_path.open("rb") as file:
        config = tomllib.load(file)

except (OSError, ValueError) as error:
    st.error(f"Cannot read Configuration: {secrets_path}")
    st.error(str(error))
    st.stop()


# Check API keys
for key in ["GEMINI_API_KEY", "STABILITY_API_KEY"]:
    if not isinstance(config.get(key), str) or not config[key].strip():
        st.error(f"Missing or empty top level entry: {key}")
        st.info(f"Edit the file: {secrets_path}")
        st.stop()


# Initialize session state
for key, default in [
    ("brief", ""),
    ("content", None),
    ("poster", None),
    ("video", None)
]:
    if key not in st.session_state:
        st.session_state[key] = default


# User inputs
idea = st.text_input(
    "Your Idea",
    "Campus Creator Club",
    max_chars=70
)

audience = st.text_input(
    "Audience",
    "College Students",
    max_chars=100
)

cta = st.text_input(
    "Call to Action",
    "Join us and Start Creating Better India!",
    max_chars=70
)


# Create the campaign brief
brief = (
    f"Idea: {idea}. "
    f"Audience: {audience}. "
    f"Call to action: {cta}."
)


# Reset generated content when inputs change
if st.session_state.get("brief") != brief:
    st.session_state.update(
        brief=brief,
        content=None,
        poster=None,
        video=None
    )


# Validate inputs
if not all(value.strip() for value in [idea, audience, cta]):
    st.info("Complete all the three fields.")
    st.stop()


# --------------------------------------------------
# 1. GENERATE CAPTIONS AND SCRIPT USING GEMINI
# --------------------------------------------------

st.subheader("1. Generate Captions and Script")

if st.button("Generate captions and script"):

    try:
        with st.spinner("Gemini is Writing...."):

            client = genai.Client(
                api_key=config["GEMINI_API_KEY"].strip()
            )

            result = client.models.generate_content(
                model=config.get(
                    "TEXT_MODEL",
                    "gemini-2.5-flash"
                ),
                contents=(
                    f"{brief} "
                    "Write Instagram and WhatsApp captions "
                    "and a 15-seconds promotional script. "
                    "Use only supplied facts. "
                    "Do not invent dates, prices or links."
                )
            )

            if not result.text:
                raise ValueError("Gemini returned no text.")

            st.session_state.content = result.text

    except Exception as error:
        st.error(f"Writing failed: {error}")


# Display generated content
if st.session_state.get("content"):

    st.write(st.session_state.content)

    st.download_button(
        "Download Writing",
        st.session_state.content,
        "Campaign.txt",
        mime="text/plain"
    )


# --------------------------------------------------
# 2. GENERATE POSTER USING STABILITY AI
# --------------------------------------------------

st.subheader("2. Generate AI Poster")

if st.button("Generate Stability Diffusion Poster"):

    try:
        with st.spinner("Stability AI is generating artwork..."):

            response = requests.post(
                "https://api.stability.ai/v2beta/stable-image/generate/sd3",

                headers={
                    "Authorization": (
                        f"Bearer {config['STABILITY_API_KEY'].strip()}"
                    ),
                    "Accept": "image/*"
                },

                files={
                    "none": ""
                },

                data={
                    
"prompt": (
    f"Create a stunning, premium promotional poster for {idea}, "
    f"designed specifically for {audience}. "

    "Use a modern futuristic creative-agency design style. "
    "Deep midnight navy background with vibrant purple, "
    "electric blue and subtle neon pink gradients. "

    "Add beautiful abstract 3D elements, glowing geometric "
    "shapes, soft light effects, dynamic compositions "
    "and elegant visual details. "

    "Create a strong visual focal point that represents "
    "creativity, innovation, technology and community. "

    "Use professional advertising photography aesthetics, "
    "cinematic lighting, rich contrast, premium color grading "
    "and polished graphic design. "

    "Keep the composition clean, balanced and visually engaging. "
    "Leave sufficient empty space for adding a headline later. "

    "Portrait poster, 2:3 aspect ratio, ultra high quality. "
    "No text, no letters, no watermark."
),
    
                    "model": "sd3.5-large-turbo",
                    "aspect_ratio": "2:3",
                    "output_format": "png"
                },

                timeout=(10, 90)
            )

            response.raise_for_status()

            # Convert API response into an image
            art = Image.open(
                io.BytesIO(response.content)
            ).convert("RGB")

            # Create poster background
            poster = Image.new(
                "RGB",
                (432, 768),
                "#071D3F"
            )

            # Add generated artwork
            poster.paste(
                ImageOps.fit(art, (432, 560)),
                (0, 0)
            )

            # Draw text on poster
            draw = ImageDraw.Draw(poster)

            draw.multiline_text(
                (20, 580),
                textwrap.fill(idea, 25),
                font=ImageFont.load_default(size=26),
                fill="#FFD447"
            )

            draw.multiline_text(
                (20, 690),
                textwrap.fill(cta, 32),
                font=ImageFont.load_default(size=20),
                fill="white"
            )

            # Save poster into memory
            output = io.BytesIO()

            poster.save(output, format="PNG")

            st.session_state.update(
                poster=output.getvalue(),
                video=None
            )

    except requests.Timeout:
        st.error(
            "Stability AI timed out. Check your account before retrying."
        )

    except requests.HTTPError as error:
        st.error(
            f"Stability API returned HTTP {error.response.status_code}"
        )

        st.code(
            error.response.text[:1000],
            language="text"
        )

    except Exception as error:
        st.error(f"Poster failed: {error}")


# Display and download poster
if st.session_state.get("poster"):

    st.image(
        st.session_state.poster,
        width=320
    )

    st.download_button(
        "Download Poster",
        st.session_state.poster,
        "poster.png",
        mime="image/png"
    )


# --------------------------------------------------
# 3. EXPORT 15-SECOND PROMOTIONAL VIDEO
# --------------------------------------------------

st.subheader("3. Export Promotional Video")

if st.button(
    "Export 15-second Promo Video",
    disabled=not st.session_state.get("poster")
):

    try:
        with st.spinner("Exporting video..."):

            with tempfile.TemporaryDirectory() as folder:

                # Create temporary file paths
                source = Path(folder) / "poster.png"
                target = Path(folder) / "promo.mp4"

                # Save poster
                source.write_bytes(
                    st.session_state.poster
                )

                # Get FFmpeg executable
                ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

                # Generate 15-second video
                command = [
                    ffmpeg_path,
                    "-y",
                    "-loop", "1",
                    "-i", str(source),
                    "-t", "15",
                    "-r", "24",
                    "-vf", "scale=432:768,format=yuv420p",
                    "-c:v", "libx264",
                    "-an",
                    "-movflags", "+faststart",
                    str(target)
                ]

                subprocess.run(
                    command,
                    check=True,
                    capture_output=True
                )

                # Store video in session state
                st.session_state.video = target.read_bytes()

    except subprocess.CalledProcessError as error:
        st.error("FFmpeg export failed.")

        st.code(
            error.stderr.decode(errors="replace")[-1000:]
        )

    except Exception as error:
        st.error(f"Video export failed: {error}")


# Display and download video
if st.session_state.get("video"):

    st.video(st.session_state.video)

    st.download_button(
        "Download Video",
        st.session_state.video,
        "promo.mp4",
        mime="video/mp4"
    )
