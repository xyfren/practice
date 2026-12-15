# Работа музыкального стримингового сервиса

Четыре теста на каждом языке проверяют список своих плейлистов, отказ при чтении чужого плейлиста, порядок треков и запрет дублей, запись повторных прослушиваний в личную историю.

Команды ниже выполняются в PowerShell из корня репозитория.

## Python

Нужны Python 3.12+ и тестовая база PostgreSQL. Если базы нет, её можно запустить в Docker.

```powershell
docker run --name practice-test-db --rm -d -e POSTGRES_PASSWORD=practice -p 127.0.0.1:55432:5432 postgres:18
docker exec practice-test-db pg_isready -h 127.0.0.1 -U postgres
```

Когда команда покажет `accepting connections`, запусти тесты. Если уже есть тестовая база, подставь её адрес.

```powershell
Set-Location Python
python -m pip install -r test-requirements.txt
$env:PRACTICE_TEST_DB_URL = 'postgresql+psycopg://postgres:practice@127.0.0.1:55432/postgres'
python -B -m unittest discover -s tests -v
Set-Location ..
```

После проверки контейнер можно остановить командой `docker stop practice-test-db`.

## Java

Нужен JDK 17 или новее. Тестовые данные хранятся в памяти.

```powershell
$build = Join-Path $env:TEMP 'practice-java-tests'
javac -encoding UTF-8 --release 17 -sourcepath Java -d $build Java/tests/OperationsTest.java
java -cp $build OperationsTest
```
