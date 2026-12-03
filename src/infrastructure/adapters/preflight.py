import shutil


class SystemPreflightChecker:
    def check(self) -> None:
        if shutil.which("ffmpeg") is None:
            raise RuntimeError("Preflight falhou: 'ffmpeg' não encontrado no PATH.")
