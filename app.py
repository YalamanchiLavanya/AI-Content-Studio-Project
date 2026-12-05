
import os
import io
import requests
import streamlit as st
import imageio_ffmpeg
import subprocess
import tempfile
import textwrap
import tomllib
import sys

from pathlib import Path
from google import genai
from PIL import Image, ImageDraw, ImageFont, ImageOps


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="AI Content Studio",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==================================================
# 2. PROFESSIONAL CSS DESIGN
# ==================================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, #29215c 0%, transparent 35%),
        radial-gradient(ellipse at 90% 30%, #102f56 0%, transparent 35%),
        linear-gradient(135deg, #080d1b, #10172a);
    color: #f1f5f9;
}

/* Main container */
.block-container {
    max-width: 1200px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Hide Streamlit branding */
#MainMenu, footer {
    visibility: hidden;
}

/* Hero section */
.hero-section {
    background: linear-gradient(
        135deg,
        rgba(31, 35, 75, 0.98),
        rgba(37, 32, 90, 0.95),
        rgba(15, 46, 80, 0.98)
    );
    border: 1px solid rgba(167, 139, 250, 0.4);
    border-radius: 25px;
    padding: 55px 30px;
    text-align: center;
    margin-bottom: 35px;
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35);
}

/* Hero badge */
.hero-tag {
    display: inline-block;
    background: rgba(139, 92, 246, 0.2);
    color: #ddd6fe;
    border: 1px solid rgba(196, 181, 253, 0.4);
    border-radius: 30px;
    padding: 9px 20px;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin-bottom: 20px;
}

/* Hero title */
.hero-title {
    font-size: 48px;
    font-weight: 900;
    letter-spacing: -1.5px;
    background: linear-gradient(
        90deg,
        #c4b5fd,
        #60a5fa,
        #f0abfc
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 15px;
}

/* Hero description */
.hero-description {
    color: #cbd5e1;
    font-size: 17px;
    line-height: 1.9;
    max-width: 750px;
    margin: auto;
}

/* Section heading */
.section-heading {
    color: #f8fafc;
    font-size: 27px;
    font-weight: 800;
    margin-top: 25px;
    margin-bottom: 8px;
}

/* Section description */
.section-description {
    color: #94a3b8;
    font-size: 14px;
    margin-bottom: 25px;
}

/* Feature cards */
.feature-card {
    background: linear-gradient(
        145deg,
        rgba(30, 41, 70, 0.95),
        rgba(20, 29, 50, 0.95)
    );
    border: 1px solid #354263;
    border-radius: 18px;
    padding: 22px;
    min-height: 145px;
    margin-bottom: 15px;
    transition: all 0.3s ease;
}

.feature-icon {
    font-size: 32px;
    margin-bottom: 10px;
}

.feature-title {
    color: #e9d5ff;
    font-size: 17px;
    font-weight: 800;
    margin-bottom: 8px;
}

.feature-description {
    color: #aab8d0;
    font-size: 13px;
    line-height: 1.6;
}

/* Input labels */
.stTextInput label {
    color: #dbeafe !important;
    font-weight: 700 !important;
}

/* Input fields */
.stTextInput input {
    background: #141e33 !important;
    color: #ffffff !important;
    border: 1px solid #394968 !important;
    border-radius: 11px !important;
    padding: 12px !important;
}

.stTextInput input:focus {
    border-color: #a78bfa !important;
    box-shadow: 0 0 0 2px rgba(139, 92, 246, 0.2) !important;
}

/* Buttons */
.stButton button {
    background: linear-gradient(
        110deg,
        #7c3aed,
        #4f46e5,
        #2563eb
    ) !important;
    color: white !important;
    border: none !important;
    border-radius: 11px !important;
    padding: 12px 20px !important;
    font-weight: 750 !important;
    min-height: 45px;
    transition: all 0.3s ease;
    box-shadow: 0 5px 18px rgba(79, 70, 229, 0.25);
}

.stButton button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(124, 58, 237, 0.4);
}

/* Disabled buttons */
.stButton button:disabled {
    background: #303b52 !important;
    color: #94a3b8 !important;
    box-shadow: none;
}

/* Download buttons */
.stDownloadButton button {
    background: linear-gradient(110deg, #059669, #0d9488) !important;
    color: white !important;
    border: none !important;
    border-radius: 11px !important;
    padding: 10px 20px !important;
    font-weight: 750 !important;
}

.stDownloadButton button:hover {
    transform: translateY(-2px);
    box-shadow: 0 5px 18px rgba(16, 185, 129, 0.3);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    border-bottom: 1px solid #354263;
}

.stTabs [data-baseweb="tab"] {
    background: #17223a;
    color: #cbd5e1;
    border-radius: 10px 10px 0 0;
    padding: 12px 20px;
}

.stTabs [aria-selected="true"] {
    background: #34256b !important;
    color: #ffffff !important;
}

/* Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(19, 29, 50, 0.65);
    border: 1px solid #354263;
    border-radius: 16px;
}

/* Markdown */
.stMarkdown {
    color: #dbeafe;
}

/* Alerts */
.stAlert {
    border-radius: 12px !important;
}

/* Images */
.stImage img {
    border-radius: 15px;
    border: 1px solid rgba(139, 92, 246, 0.4);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
}

/* Video */
video {
    border-radius: 15px;
    border: 1px solid #475569;
}

/* Spinner */
.stSpinner > div {
    border-top-color: #a78bfa !important;
}

/* Divider */
hr {
    border-color: #354263 !important;
    margin-top: 25px;
    margin-bottom: 25px;
}

/* Footer */
.custom-footer {
    text-align: center;
    color: #94a3b8;
    font-size: 13px;
    padding: 30px 10px 10px;
    border-top: 1px solid #354263;
    margin-top: 45px;
    line-height: 2;
}

/* Responsive design */
@media (max-width: 768px) {
    .hero-title {
        font-size: 32px;
    }

    .hero-section {
        padding: 30px 15px;
    }

    .hero-description {
        font-size: 14px;
    }

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. HERO SECTION
# ==================================================

st.markdown(
    """
    <div class="hero-section">
        <div class="hero-tag">
            ✨ AI POWERED CREATIVE PLATFORM
        </div>
        <h1 class="hero-title">🎨 AI Content Studio</h1>
        <p class="hero-description">
            Transform your ideas into stunning content.<br>
            Generate engaging captions, professional posters
            and promotional videos using Artificial Intelligence.
        </p>
        <p style="color:#c4b5fd;">
            <b>One idea. Three creative possibilities.</b>
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# ==================================================
# 4. INTRODUCTION
# ==================================================

st.markdown(
    '<div class="section-heading">🚀 Create Your Next Campaign</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Enter your campaign details below and let AI bring your creativity to life.'
    '</div>',
    unsafe_allow_html=True
)


# ==================================================
# 5. FEATURE CARDS
# ==================================================

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">✍️</div>
        <div class="feature-title">AI Captions & Script</div>
        <div class="feature-description">
            Create engaging social media captions and promotional scripts.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🎨</div>
        <div class="feature-title">AI Poster Generator</div>
        <div class="feature-description">
            Turn your campaign idea into attractive promotional artwork.
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
        <div class="feature-icon">🎬</div>
        <div class="feature-title">Video Export</div>
        <div class="feature-description">
            Convert your generated poster into a 15-second promotional video.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==================================================
# 6. LOAD CONFIGURATION
# ==================================================

secrets_path = (
    Path(__file__).resolve().parent
    / ".streamlit"
    / "secrets.toml"
)

try:
    with secrets_path.open("rb") as file:
        config = tomllib.load(file)

except (OSError, ValueError) as error:
    st.error("Unable to read the API configuration file.")
    st.code(str(error))
    st.stop()


# Check API keys
required_keys = [
    "GEMINI_API_KEY",
    "STABILITY_API_KEY"
]

for key in required_keys:

    if not isinstance(config.get(key), str) or not config[key].strip():

        st.error(f"Missing or empty API key: {key}")
        st.info(f"Please check your configuration file: {secrets_path}")
        st.stop()


# ==================================================
# 7. SESSION STATE
# ==================================================

defaults = {
    "brief": "",
    "content": None,
    "poster": None,
    "video": None
}

for key, default in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = default


# ==================================================
# 8. CAMPAIGN DETAILS
# ==================================================

st.markdown("---")

st.markdown(
    '<div class="section-heading">📝 Campaign Details</div>',
    unsafe_allow_html=True
)

st.caption(
    "Provide a few details to help AI create your campaign."
)

with st.container(border=True):

    col1, col2 = st.columns(2)

    with col1:

        idea = st.text_input(
            "💡 Your Campaign Idea",
            value="Campus Creator Club",
            max_chars=70,
            placeholder="Example: Campus Creator Club"
        )

        audience = st.text_input(
            "👥 Target Audience",
            value="College Students",
            max_chars=100,
            placeholder="Example: College Students"
        )

    with col2:

        cta = st.text_input(
            "📢 Call to Action",
            value="Join us and Start Creating Better India!",
            max_chars=70,
            placeholder="Example: Register Today!"
        )

        st.markdown("#### 🎯 Campaign Preview")

        st.caption(
            "Your campaign information will be used to generate "
            "captions, posters and promotional videos."
        )


# ==================================================
# 9. VALIDATE CAMPAIGN DETAILS
# ==================================================

if not all(
    value.strip()
    for value in [idea, audience, cta]
):

    st.warning("Please complete all three campaign fields.")
    st.stop()


brief = (
    f"Idea: {idea}. "
    f"Audience: {audience}. "
    f"Call to action: {cta}."
)


# Reset previous generated content when inputs change
if st.session_state.brief != brief:

    st.session_state.update(
        brief=brief,
        content=None,
        poster=None,
        video=None
    )


# ==================================================
# 10. AI CONTENT CREATION TABS
# ==================================================

st.markdown("---")

st.markdown(
    '<div class="section-heading">✨ Create Your AI Content</div>',
    unsafe_allow_html=True
)

st.caption(
    "Choose a creative tool below to generate your campaign materials."
)

tab1, tab2, tab3 = st.tabs([
    "✍️ Captions & Script",
    "🎨 AI Poster",
    "🎬 Promotional Video"
])


# ==================================================
# TAB 1: GENERATE CAPTIONS AND SCRIPT
# ==================================================

with tab1:

    with st.container(border=True):

        st.subheader("✍️ AI Caption & Script Generator")

        st.write(
            "Generate attractive Instagram and WhatsApp captions "
            "along with a 15-second promotional script."
        )

        if st.button(
            "✨ Generate Captions and Script",
            key="generate_content",
            use_container_width=True
        ):

            try:

                with st.spinner("Gemini AI is creating your content..."):

                    client = genai.Client(
                        api_key=config["GEMINI_API_KEY"].strip()
                    )

                    result = client.models.generate_content(
                        model=config.get(
                            "TEXT_MODEL",
                            "gemini-2.5-flash"
                        ),
                        contents=f"""
                        Campaign details:
                        {brief}

                        Create the following:

                        1. Instagram caption with suitable hashtags.
                        2. WhatsApp promotional caption.
                        3. A 15-second promotional video script.

                        Instructions:
                        - Use attractive and engaging language.
                        - Keep the content professional.
                        - Use only the supplied campaign facts.
                        - Do not invent dates, prices or links.
                        """
                    )

                    if not result.text:

                        raise ValueError(
                            "Gemini returned empty content."
                        )

                    st.session_state.content = result.text

                st.success("Your captions and script are ready!")

            except Exception as error:

                st.error(f"Content generation failed: {error}")


    if st.session_state.content:

        st.markdown("### 📝 Generated Content")

        with st.container(border=True):

            st.markdown(st.session_state.content)

        st.download_button(
            "⬇️ Download Captions and Script",
            data=st.session_state.content,
            file_name="Campaign_Content.txt",
            mime="text/plain",
            use_container_width=True
        )


# ==================================================
# TAB 2: GENERATE AI POSTER
# ==================================================

with tab2:

    with st.container(border=True):

        st.subheader("🎨 AI Poster Generator")

        st.write(
            "Create professional promotional artwork "
            "using Stability AI."
        )

        if st.button(
            "🎨 Generate AI Poster",
            key="generate_poster",
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Stability AI is generating your poster..."
                ):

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
                                f"Create a premium promotional poster for {idea}, "
                                f"designed specifically for {audience}. "

                                "Use a modern futuristic creative agency design. "
                                "Deep midnight navy background with vibrant purple, "
                                "electric blue and subtle neon pink gradients. "

                                "Add beautiful abstract 3D elements, glowing "
                                "geometric shapes, soft light effects and "
                                "dynamic compositions. "

                                "Create a strong visual focal point representing "
                                "creativity, innovation, technology and community. "

                                "Use cinematic lighting, rich contrast, premium "
                                "color grading and polished graphic design. "

                                "Keep the composition clean and balanced. "
                                "Leave sufficient empty space for adding a "
                                "headline later. "

                                "Portrait poster, 2:3 aspect ratio, "
                                "high quality. No text, no letters, no watermark."
                            ),

                            "model": "sd3.5-large-turbo",
                            "aspect_ratio": "2:3",
                            "output_format": "png"
                        },

                        timeout=(10, 90)
                    )

                    response.raise_for_status()

                    # Read generated image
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

                    # Draw campaign text
                    draw = ImageDraw.Draw(poster)

                    title_font = ImageFont.load_default(size=26)
                    cta_font = ImageFont.load_default(size=20)

                    draw.multiline_text(
                        (20, 580),
                        textwrap.fill(idea, 25),
                        font=title_font,
                        fill="#FFD447",
                        spacing=5
                    )

                    draw.multiline_text(
                        (20, 690),
                        textwrap.fill(cta, 32),
                        font=cta_font,
                        fill="white",
                        spacing=4
                    )

                    # Convert poster into bytes
                    output = io.BytesIO()

                    poster.save(
                        output,
                        format="PNG"
                    )

                    st.session_state.update(
                        poster=output.getvalue(),
                        video=None
                    )

                st.success("Your AI poster has been generated!")

            except requests.Timeout:

                st.error(
                    "Stability AI timed out. Please try again later."
                )

            except requests.HTTPError as error:

                st.error(
                    f"Stability API error: HTTP "
                    f"{error.response.status_code}"
                )

                st.code(
                    error.response.text[:1000],
                    language="text"
                )

            except Exception as error:

                st.error(f"Poster generation failed: {error}")


    # Display poster
    if st.session_state.poster:

        st.markdown("### 🖼️ Your Generated Poster")

        col1, col2 = st.columns([1, 1])

        with col1:

            st.image(
                st.session_state.poster,
                use_container_width=True
            )

        with col2:

            st.markdown("#### 🎉 Poster Ready!")

            st.write(
                "Your promotional poster is ready. "
                "You can download it or continue to create a video."
            )

            st.download_button(
                "⬇️ Download Poster",
                data=st.session_state.poster,
                file_name="AI_Campaign_Poster.png",
                mime="image/png",
                use_container_width=True
            )


# ==================================================
# TAB 3: EXPORT PROMOTIONAL VIDEO
# ==================================================

with tab3:

    with st.container(border=True):

        st.subheader("🎬 Promotional Video Generator")

        st.write(
            "Convert your generated poster into a "
            "15-second promotional video."
        )

        if not st.session_state.poster:

            st.info(
                "First generate your AI poster in the AI Poster tab."
            )

        if st.button(
            "🎬 Export 15-Second Promotional Video",
            key="generate_video",
            disabled=not st.session_state.poster,
            use_container_width=True
        ):

            try:

                with st.spinner(
                    "Creating your promotional video..."
                ):

                    with tempfile.TemporaryDirectory() as folder:

                        # Temporary file paths
                        source = Path(folder) / "poster.png"
                        target = Path(folder) / "promo.mp4"

                        # Save poster
                        source.write_bytes(
                            st.session_state.poster
                        )

                        # Get FFmpeg executable
                        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

                        # Create 15-second video
                        command = [
                            ffmpeg_path,
                            "-y",
                            "-loop", "1",
                            "-i", str(source),
                            "-t", "15",
                            "-r", "24",
                            "-vf", "scale=432:768,format=yuv420p",
                            "-c:v", "libx264",
                            "-preset", "veryfast",
                            "-crf", "23",
                            "-an",
                            "-movflags", "+faststart",
                            str(target)
                        ]

                        subprocess.run(
                            command,
                            check=True,
                            capture_output=True
                        )

                        # Store video
                        st.session_state.video = target.read_bytes()

                st.success("Your promotional video is ready!")

            except subprocess.CalledProcessError as error:

                st.error("FFmpeg video export failed.")

                st.code(
                    error.stderr.decode(
                        errors="replace"
                    )[-1500:]
                )

            except Exception as error:

                st.error(f"Video export failed: {error}")


    # Display generated video
    if st.session_state.video:

        st.markdown("### 🎥 Your Promotional Video")

        st.video(st.session_state.video)

        st.download_button(
            "⬇️ Download Promotional Video",
            data=st.session_state.video,
            file_name="AI_Promotional_Video.mp4",
            mime="video/mp4",
            use_container_width=True
        )


# ==================================================
# 11. FOOTER
# ==================================================
st.markdown(
    """
    <div class="custom-footer">
        <h3 style="border:0; color:#c4b5fd;">
            🎨 AI Content Studio
        </h3>
        <p>Powered by Gemini AI · Stability AI · Streamlit</p>
        <p>Turning Ideas Into Creative Experiences ✨</p>
    </div>
    """,
    unsafe_allow_html=True
)