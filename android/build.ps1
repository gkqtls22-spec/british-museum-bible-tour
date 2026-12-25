$ErrorActionPreference = "Stop"
# 대영박물관 투어 안드로이드 앱 만들기 (윈도우)
#   powershell -ExecutionPolicy Bypass -File android\build.ps1
# 먼저 화면 파일을 새로 만든다: python tools\build_app_assets.py
$B   = "C:\Users\hanbe\AndroidBuild"
$SDK = "$B\sdk"; $BT = "$SDK\build-tools\34.0.0"; $JAR = "$SDK\platforms\android-34\android.jar"
$env:JAVA_HOME = "$B\jdk"; $env:Path = "$B\jdk\bin;$env:Path"
$HOME_DIR = $PSScriptRoot
if (-not (Test-Path "$HOME_DIR\assets\index.html")) { throw "android\assets 가 없습니다. 먼저 python tools\build_app_assets.py 를 실행하세요." }
# aapt2는 한글이 들어간 폴더 경로를 못 읽어서 영문 경로 작업 폴더로 복사해서 빌드한다
$P = "$B\work\bmtour"; $O = "$P\build"
if (Test-Path $P) { Remove-Item -Recurse -Force $P }
New-Item -ItemType Directory -Force $P | Out-Null
foreach ($x in "res","src","assets","AndroidManifest.xml") { Copy-Item -Recurse "$HOME_DIR\$x" "$P\$x" }
New-Item -ItemType Directory -Force "$O\classes","$O\dex" | Out-Null

& "$BT\aapt2.exe" compile --dir "$P\res" -o "$O\res.zip"; if ($LASTEXITCODE) { throw "aapt2 compile" }
& "$BT\aapt2.exe" link -o "$O\base.apk" -I $JAR --manifest "$P\AndroidManifest.xml" -A "$P\assets" "$O\res.zip" --min-sdk-version 24 --target-sdk-version 34 -0 jpg -0 png; if ($LASTEXITCODE) { throw "aapt2 link" }
$javaFiles = Get-ChildItem -Recurse "$P\src" -Filter *.java | ForEach-Object FullName
& javac -source 11 -target 11 -nowarn -encoding UTF-8 -classpath $JAR -d "$O\classes" $javaFiles; if ($LASTEXITCODE) { throw "javac" }
$cls = Get-ChildItem -Recurse "$O\classes" -Filter *.class | ForEach-Object FullName
& "$BT\d8.bat" --lib $JAR --min-api 24 --output "$O\dex" $cls; if ($LASTEXITCODE) { throw "d8" }

Copy-Item "$O\base.apk" "$O\unsigned.apk"
Add-Type -AssemblyName System.IO.Compression.FileSystem
$z = [System.IO.Compression.ZipFile]::Open("$O\unsigned.apk", "Update")
[System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($z, "$O\dex\classes.dex", "classes.dex") | Out-Null
$z.Dispose()
& "$BT\zipalign.exe" -f -p 4 "$O\unsigned.apk" "$O\aligned.apk"; if ($LASTEXITCODE) { throw "zipalign" }

# 서명 키는 이 PC에만 둔다(저장소에 올리지 않음). 키를 바꾸면 기존 앱 위에 업데이트가 안 된다.
$KS = "$B\bm-tour.keystore"
if (-not (Test-Path $KS)) {
  & keytool -genkeypair -keystore $KS -alias app -keyalg RSA -keysize 2048 -validity 10000 -storepass bmtourapp -keypass bmtourapp -dname "CN=British Museum Bible Tour" | Out-Null
}
& "$BT\apksigner.bat" sign --ks $KS --ks-pass pass:bmtourapp --key-pass pass:bmtourapp --out "$O\signed.apk" "$O\aligned.apk"; if ($LASTEXITCODE) { throw "apksigner" }
& "$BT\apksigner.bat" verify "$O\signed.apk"; if ($LASTEXITCODE) { throw "verify" }
$OUT = "$HOME_DIR\대영박물관투어_안드로이드.apk"
Copy-Item -Force "$O\signed.apk" $OUT
"BUILD OK: $OUT  ($([math]::Round((Get-Item $OUT).Length/1MB, 1)) MB)"
