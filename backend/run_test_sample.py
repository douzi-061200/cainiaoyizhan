"""
一键运行当前文件夹里的测试样例视频解析流程。

直接运行本文件即可生成样例视频 DNA。
"""

from sample_analysis_pipeline import analyze_sample_video


TEST_VIDEO_PATH = "测试用例/main_video_69454902000000001f00cf16.mp4"
OUTPUT_DIR = "sample_pipeline_results"


def main():
    analyze_sample_video(
        video_path=TEST_VIDEO_PATH,
        output_dir=OUTPUT_DIR,
        audio_method="local",
        audio_model="base",
        audio_language="zh",
    )


if __name__ == "__main__":
    main()
