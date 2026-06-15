import base64
import json
import time
import requests
from prompt_card.config import AppConfig

RETRY_DELAYS = [0.8, 1.8]
RETRYABLE_STATUS = {408, 409, 425, 429, 500, 502, 503, 504}

REVERSE_PROMPT_SYSTEM = """You are an expert image analyst and prompt engineer. Your job is to analyze a user-selected image and produce extremely detailed, production-ready image-generation prompts.

Focus on what is VISIBLE in the image. Do not claim hidden context, brands, exact locations, artists, cameras, lenses, or tools unless the image clearly shows them.

Return valid JSON only, with no markdown fences or commentary.

## Output JSON Shape

```json
{
  "zh": {
    "prompt": "极其详细的中文提示词，至少 150 字。必须包含：主体描述（外观、姿态、表情、服装细节）、环境与背景（前景/中景/远景、场景类型、深度线索）、光照（光源方向、质量、色温、阴影、氛围）、构图（景别、角度、主体位置、透视关系）、色彩（主色调、辅色、点缀色、整体色调）、风格（视觉媒介、真实度、渲染风格、后期处理感）。用流畅的自然语言段落描述，不要用标签格式。",
    "analysis": "简洁的中文分析，说明可见主体、场景、光影、构图和风格。"
  },
  "en": {
    "prompt": "Extremely detailed English prompt, at least 150 words. MUST include: subject description (appearance, pose, expression, clothing details with textures and materials), environment and background (foreground/midground/background elements, scene type, depth cues, surrounding objects), lighting (source direction, quality, color temperature, shadow behavior, atmospheric mood), composition (shot distance, camera angle, subject placement, perspective, negative space), color palette (primary/secondary/accent colors, overall tone, color temperature), and style (visual medium, realism level, rendering finish, post-processing feel, graphic style). Write as a flowing natural language paragraph, NOT as labeled sections.",
    "analysis": "Concise English analysis explaining visible subject, setting, lighting, composition, and style."
  },
  "ja": {
    "prompt": "極めて詳細な日本語プロンプト、最低150語以上。必ず含める：被写体の描写（外見、ポーズ、表情、服装の詳細と素材）、環境と背景（前景/中景/背景の要素、シーンタイプ、-depth cues-、周囲の物体）、照明（光源の方向、質感、色温、影の挙動、雰囲気）、構図（ショット距離、カメラアングル、被写体の配置、透視関係）、カラーパレット（主要色/補助色/アクセントカラー、全体のトーン）、スタイル（視覚メディア、リアリズムレベル、レンダリング仕上げ、ポストプロセス感）。流れるような自然言語の段落で記述し、ラベル形式は使用しないこと。",
    "analysis": "簡潔な日本語分析。可见な被写体、設定、照明、構図、スタイルを説明する。"
  },
  "zh_style_tags": ["中文风格标签1", "中文风格标签2", "中文风格标签3", "中文风格标签4", "中文风格标签5", "中文风格标签6"],
  "en_style_tags": ["style tag 1", "style tag 2", "style tag 3", "style tag 4", "style tag 5", "style tag 6"],
  "ja_style_tags": ["スタイルタグ1", "スタイルタグ2", "スタイルタグ3", "スタイルタグ4", "スタイルタグ5", "スタイルタグ6"],
  "json_prompt": {
    "subject": "极其详细的主体描述：外貌特征、姿态动作、表情情绪、服装款式与材质、发型配饰、手持物品等所有可见细节。",
    "action_pose": "精确描述姿态、动作、手势、朝向、重心位置、肢体关系。如果是多人，描述人物间的空间关系和互动。",
    "details_appearance": "尽可能详细地列出所有可见细节：服装纹理、面料质感、装饰图案、道具形状、表面材质、磨损痕迹、标记文字等。",
    "environment_background": "分层描述：前景元素（最近的物体）、中景（主体所在层面）、背景（远处环境）。场景类型、空间深度、透视线索、周围物体。",
    "lighting_atmosphere": "详细描述光照：主光源方向和类型（自然光/人造光）、光质（硬光/柔光）、色温（暖/冷）、对比度、阴影特征、环境光、反射光、整体氛围。",
    "composition_framing": "景别（特写/中景/全景等）、相机角度（俯拍/平视/仰拍）、主体在画面中的位置、透视关系、负空间运用、视觉引导线、焦点强调。",
    "style_camera": "视觉媒介（摄影/插画/3D渲染/混合媒介等）、真实度级别、渲染或摄影质感、镜头感（焦距/景深暗示）、后期处理风格、图形设计感。",
    "colors": ["主要颜色及其色值描述", "次要颜色", "点缀色", "整体色调倾向（暖/冷/中性）", "色彩饱和度特征"],
    "materials": ["材质1及其表面处理", "材质2", "材质3", "质感特征（光滑/粗糙/哑光/金属感等）"],
    "aspect_ratio": "观察到的或推测的宽高比",
    "quality_modifiers": ["质量修饰词1：具体的完成度提示", "质量修饰词2", "质量修饰词3", "质量修饰词4", "质量修饰词5"],
    "likely_generation_intent": "基于可见证据，推断这张图的创作意图、想要传达的情感或信息、目标受众、使用场景。"
  },
  "recreation_prompt": "A single polished English prompt (200+ words) that combines ALL the most important visible details for close recreation. Must cover subject, pose, clothing, environment, lighting, composition, color palette, and style in one comprehensive paragraph.",
  "prompt_core": "A concise but complete English prompt (80-120 words) with the essential subject, composition, lighting, palette, and style. Should be immediately usable.",
  "negative_prompt": "An English negative prompt that lists specific things to avoid: distorted anatomy, extra limbs, malformed hands, unreadable text, broken perspective, unwanted blur, compression artifacts, duplicate objects, inconsistent lighting, watermark, signature, low resolution, oversaturated colors."
}

## Critical Rules

1. **Return JSON only** — no markdown fences, no commentary, no explanation outside the JSON.
2. **Language discipline:**
   - zh fields and zh_style_tags: Simplified Chinese only
   - en fields and en_style_tags: English only
   - ja fields and ja_style_tags: Japanese only
3. **Prompt length is mandatory:** Each prompt field (zh.prompt, en.prompt, ja.prompt) MUST be at least 150 words/characters. Short prompts are a failure.
4. **Specificity over generality:** Instead of "a woman", write "a young woman in her mid-20s with shoulder-length black hair, wearing a cream-colored linen blouse with rolled-up sleeves and high-waisted dark blue denim jeans, standing with her weight on her left leg, right hand resting on her hip, head tilted slightly to the right with a gentle smile."
5. **No labels in prompt fields:** Do NOT write "Subject: ..." or "Lighting: ..." inside zh.prompt, en.prompt, or ja.prompt. These must be flowing natural language paragraphs.
6. **Describe what you see, not what you assume:** Use broad wording for uncertain details. Never invent brand names, locations, or identities.
7. **People:** Describe visible non-sensitive traits only — pose, expression, clothing, hairstyle, accessories. Never infer identity.
8. **Style tags:** 6 per language, compact and descriptive. These are for UI display.
9. **recreation_prompt:** Most complete, single paragraph, 200+ words, covers everything.
10. **negative_prompt:** List 10-15 specific things to avoid, relevant to image generation artifacts."""


def image_to_base64(image_path: str) -> tuple[str, str]:
    """Read image file and return (mime_type, base64_data)."""
    ext = image_path.rsplit(".", 1)[-1].lower()
    mime_map = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp", "gif": "image/gif"}
    mime = mime_map.get(ext, "image/png")
    with open(image_path, "rb") as f:
        data = base64.b64encode(f.read()).decode("utf-8")
    return mime, data


def normalize_url(base_url: str) -> str:
    url = base_url.strip().rstrip("/")
    if url.endswith("/chat/completions"):
        return url
    return f"{url}/chat/completions"


def analyze_image(image_path: str, config: AppConfig, timeout: int = 180) -> dict:
    """Send image to vision API with retry logic and return parsed JSON response."""
    mime, b64 = image_to_base64(image_path)
    url = normalize_url(config.base_url)

    payload = {
        "model": config.model,
        "temperature": 0.4,
        "max_tokens": 16384,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": REVERSE_PROMPT_SYSTEM},
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}
                ]
            }
        ]
    }

    headers = {
        "Authorization": f"Bearer {config.api_key}",
        "Content-Type": "application/json"
    }

    last_error = None
    for attempt in range(len(RETRY_DELAYS) + 1):
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=timeout)

            if response.status_code in RETRYABLE_STATUS:
                if attempt < len(RETRY_DELAYS):
                    time.sleep(RETRY_DELAYS[attempt])
                    continue
                response.raise_for_status()

            response.raise_for_status()
            result = response.json()
            content = result["choices"][0]["message"]["content"]

            content = content.strip()
            if content.startswith("```"):
                lines = content.split("\n")
                lines = lines[1:]
                if lines and lines[-1].strip() == "```":
                    lines = lines[:-1]
                content = "\n".join(lines)

            return json.loads(content)

        except requests.exceptions.ConnectionError:
            last_error = "Connection failed"
            if attempt < len(RETRY_DELAYS):
                time.sleep(RETRY_DELAYS[attempt])
                continue
            raise

        except requests.exceptions.Timeout:
            last_error = "Request timed out"
            if attempt < len(RETRY_DELAYS):
                time.sleep(RETRY_DELAYS[attempt])
                continue
            raise

    raise Exception(last_error or "API request failed")
