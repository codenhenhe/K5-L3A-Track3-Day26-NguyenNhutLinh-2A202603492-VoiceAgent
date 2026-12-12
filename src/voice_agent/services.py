"""Factory tạo service STT / LLM / TTS / VAD từ AgentConfig.

Muốn thêm provider mới: thêm nhánh trong hàm tương ứng, thêm tên vào
``*_PROVIDERS`` trong config.py, thêm API key vào ``API_KEY_ENV`` và viết test.
Constructor của Pipecat không mở kết nối mạng, nên test được với key giả.
"""

from __future__ import annotations

from typing import Any

from .config import AgentConfig


def _language(code: str):
    from pipecat.transcriptions.language import Language

    return Language(code)


def _drop_empty(**kwargs: Any) -> dict[str, Any]:
    return {k: v for k, v in kwargs.items() if v not in (None, "")}


OPENROUTER_API_URL = "https://openrouter.ai/api/v1"


def build_stt(cfg: AgentConfig):
    model = cfg.model_for("stt")
    if cfg.stt_provider == "openai":
        from pipecat.services.openai.stt import OpenAISTTService

        return OpenAISTTService(
            api_key=cfg.api_key("openai"),
            base_url=OPENROUTER_API_URL if model.startswith("openai/") else None,
            settings=OpenAISTTService.Settings(
                **_drop_empty(model=model, language=_language(cfg.language))
            ),
        )
    if cfg.stt_provider == "deepgram":
        from pipecat.services.deepgram.stt import DeepgramSTTService

        return DeepgramSTTService(
            api_key=cfg.api_key("deepgram"),
            settings=DeepgramSTTService.Settings(
                **_drop_empty(model=model, language=_language(cfg.language))
            ),
        )
    raise ValueError(f"STT provider không hỗ trợ: {cfg.stt_provider}")


def build_llm(cfg: AgentConfig, system_instruction: str):
    common = _drop_empty(
        model=cfg.model_for("llm"),
        system_instruction=system_instruction,
        temperature=cfg.llm_temperature,
        max_tokens=cfg.llm_max_tokens,
    )
    if cfg.llm_provider == "openai":
        from pipecat.services.openai.llm import OpenAILLMService

        return OpenAILLMService(
            **_drop_empty(api_key=cfg.api_key("openai"), base_url=cfg.llm_base_url),
            settings=OpenAILLMService.Settings(**common),
        )
    if cfg.llm_provider == "anthropic":
        from pipecat.services.anthropic.llm import AnthropicLLMService

        return AnthropicLLMService(
            api_key=cfg.api_key("anthropic"),
            settings=AnthropicLLMService.Settings(**common),
        )
    raise ValueError(f"LLM provider không hỗ trợ: {cfg.llm_provider}")


def build_tts(cfg: AgentConfig):
    model = cfg.model_for("tts")
    if cfg.tts_provider == "openai":
        if "/" in model:
            from pipecat.frames.frames import TTSAudioRawFrame
            from pipecat.services.openai.tts import OpenAITTSService

            class OpenRouterTTSService(OpenAITTSService):
                async def run_tts(self, text: str, context_id: str):
                    # OpenRouter accepts the selected model's voice IDs.
                    async with self._client.audio.speech.with_streaming_response.create(
                        model=self._settings.model,
                        voice=self._settings.voice,
                        input=text,
                        response_format="pcm",
                    ) as response:
                        await self.start_tts_usage_metrics(text)
                        async for chunk in response.iter_bytes(self.chunk_size):
                            await self.stop_ttfb_metrics()
                            yield TTSAudioRawFrame(
                                chunk, self.sample_rate, 1, context_id=context_id
                            )

            return OpenRouterTTSService(
                api_key=cfg.api_key("openai"),
                base_url=OPENROUTER_API_URL,
                settings=OpenAITTSService.Settings(
                    model=model,
                    voice=cfg.tts_voice,
                    speed=cfg.tts_speed,
                    instructions=cfg.tts_instructions or None,
                ),
            )
        from pipecat.services.openai.tts import OpenAIRealtimeTTSService

        return OpenAIRealtimeTTSService(
            api_key=cfg.api_key("openai"),
            settings=OpenAIRealtimeTTSService.Settings(
                **_drop_empty(
                    model=model,
                    voice=cfg.tts_voice,
                    language=_language(cfg.language),
                    speed=cfg.tts_speed,
                    instructions=cfg.tts_instructions,
                )
            ),
        )
    if cfg.tts_provider == "cartesia":
        from pipecat.services.cartesia.tts import CartesiaTTSService

        return CartesiaTTSService(
            api_key=cfg.api_key("cartesia"),
            settings=CartesiaTTSService.Settings(
                **_drop_empty(model=model, voice=cfg.tts_voice, language=_language(cfg.language))
            ),
        )
    raise ValueError(f"TTS provider không hỗ trợ: {cfg.tts_provider}")


def build_vad(cfg: AgentConfig):
    from pipecat.audio.vad.silero import SileroVADAnalyzer
    from pipecat.audio.vad.vad_analyzer import VADParams

    return SileroVADAnalyzer(
        params=VADParams(confidence=cfg.vad_confidence, stop_secs=cfg.vad_stop_secs)
    )
