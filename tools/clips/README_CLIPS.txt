Как правильно положить CLIPS

Текущая Windows-сборка CLIPS обычно содержит:
- CLIPSDOS.exe        — консольная версия, именно она нужна web-системе
- CLIPSIDE.exe        — графическая IDE, она НЕ подходит для запуска сценариев из Python
- CLIPSCLRWrapper.dll — библиотека, нужна CLIPSIDE/сборке
- System.Net.Http.dll — библиотека, нужна CLIPSIDE/сборке
- CLIPSIDE.exe.config — конфиг IDE

Лучше положить в эту папку tools/clips весь набор файлов из папки CLIPS:
CLIPSDOS.exe, CLIPSIDE.exe, DLL и config.

Минимально для web-системы нужен CLIPSDOS.exe.
Если положить только CLIPSIDE.exe, система специально не будет использовать его как основной раннер,
потому что это GUI-приложение, а не консольный CLIPS для пакетного запуска.

После копирования файлов перезапусти web-систему.
