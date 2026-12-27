import os
root = os.environ['GITHUB_WORKSPACE'] + '/V2flyNG/app/src/main/'

def patch(path, old, new):
    s = open(root + path, encoding='utf-8').read()
    assert old in s, 'not found: ' + old
    open(root + path, 'w', encoding='utf-8').write(s.replace(old, new, 1))

# bold, dark name in the side menu
patch('res/layout/nav_header.xml', 'android:fontFamily="@font/montserrat_thin"',
      'android:fontFamily="sans-serif"\n        android:textStyle="bold"\n        android:textColor="#0A1A3A"')
# name at the top of the main screen instead of "Configuration"
patch('java/com/v2ray/ang/ui/MainActivity.kt', 'title = getString(R.string.title_server)',
      'title = getString(R.string.app_name)')
