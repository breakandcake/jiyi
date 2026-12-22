[app]
title = 集易
package.name = jiyi
package.domain = org.jiyi
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttc,ttf
version = 1.0
requirements = python3==3.13.9,hostpython3==3.13.9,kivy==2.3.1,openssl,sqlite3,pyjnius,android,setuptools,certifi,charset-normalizer,idna,urllib3,requests
hostpython3_version = 3.11.9
android.p4a.python_version = 3.11.9
orientation = portrait
fullscreen = 0
android.build_tools_version = 35.0.0
android.skip_update = True

[buildozer]
log_level = 2
warn_on_root = 1
