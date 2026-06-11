This round will be conducted in the form of a Take-home Challenge. You will have one week to complete the technical task provided by our team.
 
The topic of this challenge is:
 
AI-powered Automated Course Video Generation System
 
In a real business scenario, we hope to convert a complete course teaching script into a full course explanation video as automatically as possible. The system should take a course script as input and automatically generate structured course content, PPT slides, corresponding speaker scripts, natural AI voiceover, and finally synthesize everything into a complete course explanation video.
 
In addition to generating PPT slides and voiceover, we would also like the video to include visual guidance during the explanation process. For example, when the voiceover is explaining a specific knowledge point or slide element, the corresponding content on the PPT should be clearly highlighted, such as by using an orange highlight box, highlighted region, or another suitable visual cue to guide the audience’s attention.
 
The course script required for this task will be provided as an email attachment. Please design and implement your system based on the attached script.
 
For this challenge, we expect you to complete a runnable MVP system. The core objectives include:
 
Input a complete course teaching script;
 
Automatically break down the script into a course structure suitable for PPT presentation;
 
Automatically generate a PPT file or PPT-style slide pages;
 
Generate a corresponding speaker script for each slide;
 
Use an AI TTS tool to generate natural Chinese voiceover;
 
Automatically synthesize the video based on the audio duration of each slide;
 
Output a complete MP4 course explanation video.
 
We are providing a reference solution for this task. You may use it as a source of inspiration, but you are not required to follow it exactly. We also encourage you to explore a better, simpler, or higher-quality implementation based on your own understanding.
 
The reference solution is as follows:
 
Use an LLM to structure the input course script, breaking the original script into a course outline, PPT slide structure, slide titles, slide bullet points, and corresponding speaker scripts;
 
Use an LLM to rewrite each speaker script into a more natural Chinese narration script suitable for AI voiceover, with special attention to sentence breaks, pauses, tone, and teaching style;
 
We recommend that you first try using Codex, or other AI coding agents such as Claude Code, Cursor Agent, etc., to automatically generate PPT-building code, and combine it with tools such as python-pptx, PptxGenJS, or Marp to generate PPT files or PPT-style pages based on the structured output;
 
Use MiniMax Speech, Gemini TTS, OpenAI TTS, or another TTS service to generate AI voiceover audio for each slide’s speaker script;
 
Export PPT slides as images, or directly generate static slide images;
 
Use MoviePy, FFmpeg, or other video processing tools to generate video segments based on each slide’s audio duration, and optionally generate and add subtitles using the speaker script, Whisper, or faster-whisper;
 
Combine all slide video segments into a complete course explanation video;
 
Optionally generate subtitles based on the speaker script, Whisper, or faster-whisper, and overlay them onto the video.
 
A recommended system workflow is:
 
Input course script
→ LLM breaks down the course structure and PPT pages
→ Generate slide content and speaker script for each page
→ Automatically generate PPT
→ Generate AI voiceover slide by slide
→ Export PPT slides as images
→ Generate video segments based on each slide’s audio duration
→ Automatically generate subtitles
→ Output the final MP4 video
 
You are free to choose your own technical solution and tools. For example, you may use Python, FastAPI, Streamlit, React, MoviePy, FFmpeg, python-pptx, PptxGenJS, OpenAI, Gemini, MiniMax, Claude, Codex, Cursor, or any other AI tools and open-source tools that you find appropriate.
 
We encourage you to actively use advanced AI coding tools to improve development efficiency. However, the final deliverable should still demonstrate your understanding of system design, engineering implementation, automation workflow, and product experience.
 
We do not expect you to build a fully commercial-grade system, but we do expect you to complete a version that has a clear structure, complete logic, and can be run and demonstrated. If time allows, you may also go beyond the basic requirements and add your own improvements, such as:
 
Improving the visual design quality of the PPT slides;
 
Adding multiple PPT templates;
 
Supporting different AI voice options;
 
Adding subtitle generation;
 
Adding a frontend upload and download interface;
 
Adding video generation progress display;
 
Adding error handling and logging;
 
Providing a clearer project architecture and deployment guide;
 
Using Codex, Claude Code, Cursor, or other AI coding tools to build a higher-quality automated PPT generation system;
 
Comparing different TTS services and explaining your selection.
 
Your final submission should include:
 
A GitHub repository link or a compressed code package;
 
A README document explaining the project features, tech stack, setup instructions, and usage guide;
 
One sample input course script;
 
The generated PPT file or PPT-style slide pages;
 
The final MP4 video generated by your system;
 
If subtitle functionality is included, please submit the subtitle file or the video with subtitles;
 
If any third-party APIs are used, please explain the services used, how they are called, and how to configure them;
 
If any part is unfinished, please explain the reason and future optimization ideas in the README.
 
The submission deadline is 11:59 PM on the 7th day after you receive this task. Please send all required materials to us before the deadline.
 
This round of evaluation will focus on the following aspects:
 
Whether you understand the real business requirement and can break it down into reasonable technical modules;
 
Whether the system can automatically generate a complete video from the input script;
 
Whether the PPT content structure is clear and the slides have a basic level of professionalism;
 
Whether the AI voiceover sounds natural and is suitable for a course explanation scenario;
 
Whether the video synthesis workflow is stable;
 
Whether the code structure is clear and easy to maintain and extend;
 
Whether the README is complete and allows others to quickly run the project;
 
Whether you use AI tools reasonably to improve development efficiency, rather than only making simple API calls;
 
Whether you can propose your own optimization ideas or better implementation approaches based on the reference solution.