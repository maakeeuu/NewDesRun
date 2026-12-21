# Два игрока через Unity Multiplayer Services

Игроки подключаются друг к другу по коду закрытой сессии. Владелец сессии ведёт мир. Одиночный режим использует те же правила без авторизации. Сетевая игра нужна двум друзьям, которым не требуется выделенный сервер или защита от нечестной игры со стороны ведущего.

## Основания выбора

* ProjectSettings/ProjectVersion.txt содержит «m_EditorVersion: 6000.6.10f1».
* Packages/manifest.json содержит «com.unity.netcode.gameobjects»: «2.14.0», «com.unity.services.multiplayer»: «2.6.0» и «com.unity.services.authentication»: «3.9.1».
* В Packages/packages-lock.json для com.unity.transport записано «version»: «6.6.0».
* В Runtime пакета Unity Multiplayer Services проверены MultiplayerService.cs с «Task<IHostSession> CreateSessionAsync», «Task<ISession> JoinSessionByCodeAsync», SessionOptionsExtensions.cs с «WithRelayNetwork» и GameObjectsNetcodeNetworkHandler.cs с «NetworkManager.Singleton». Сессия сама запускает транспорт.
* В NGO проверены NetworkManager.cs с «public void AddNetworkPrefab», NetworkObject.cs с «public void Spawn», документация basics/networkvariable.md и advanced-topics/message-system/rpc.md. Сетевой объект хранит один снимок игры. Это упрощает поздний вход и исключает отдельную передачу каждой вещи.

## Правила сеанса

Одна сцена. Хост управляет Уолтером, гость Джесси. На сервер поступают направление движения и отдельные команды. Сервер проверяет дистанцию, наличие ресурсов, занятость лаборатории каждым игроком и результат сделки. Анимации, музыка и диалоги воспроизводятся на каждом ПК. На каждом ПК работает своя мини-игра. Сервер ограничивает оценку и однократно списывает набор при завершении, но доверяет результату испытания на клиенте.

Частота обновлений 20 Гц. Целевой бюджет на клиента до 10 КБ/с на игровые данные при задержке до 150 мс, без отката и предсказания. Два участника, один общий рюкзак, два независимых положения. Локальное сохранение у ведущего. При выходе ведущего сеанс заканчивается. Миграция ведущего вне первой сборки.
