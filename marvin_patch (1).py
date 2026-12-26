import os
root = os.environ['GITHUB_WORKSPACE'] + '/V2flyNG/app/src/main/'

def patch(path, old, new):
    s = open(root + path).read()
    assert old in s, 'not found: ' + old
    open(root + path, 'w').write(s.replace(old, new, 1))

M = 'java/com/v2ray/ang/ui/MainActivity.kt'
P = 'com.v2ray.ang.handler.MmkvManager'

# built-in servers, and long-press for automatic choice
patch(M, '        migrateLegacy()\n', '''        migrateLegacy()
        addBuiltInServers()
        binding.fab.setOnLongClickListener { autoConnect(); true }
''')
# reset the timer whenever the button is tapped
patch(M, 'binding.fab.setOnClickListener {\n', f'''binding.fab.setOnClickListener {{
            {P}.encodeSettings("marvin_start", "")
''')
# timer
patch(M, 'adapter.isRunning = isRunning\n', 'adapter.isRunning = isRunning\n            showTimer(isRunning)\n')

patch(M, '    private fun startV2Ray() {', '''    private var timerJob: kotlinx.coroutines.Job? = null

    private fun showTimer(running: Boolean) {
        timerJob?.cancel()
        supportActionBar?.subtitle = null
        if (!running) return
        var start = %(P)s.decodeSettingsString("marvin_start")?.toLongOrNull()
        if (start == null) {
            start = System.currentTimeMillis()
            %(P)s.encodeSettings("marvin_start", start.toString())
        }
        val from: Long = start
        timerJob = lifecycleScope.launch(Dispatchers.Main) {
            while (true) {
                val t = (System.currentTimeMillis() - from) / 1000
                supportActionBar?.subtitle = String.format("Connected %%02d:%%02d:%%02d", t / 3600, t / 60 %% 60, t %% 60)
                delay(1000L)
            }
        }
    }

    private fun addBuiltInServers() {
        val link = "https://raw.githubusercontent.com/morpheusadam/v2ray-config/main/subs/bundles/vmess.txt"
        if (%(P)s.decodeSubscriptions().any { it.second.url == link }) return
        %(P)s.encodeSubscription(
            java.util.UUID.randomUUID().toString().replace("-", ""),
            com.v2ray.ang.dto.SubscriptionItem(remarks = "FREE", url = link)
        )
        initGroupTab()
        importConfigViaSub()
    }

    private fun autoConnect() {
        if (mainViewModel.isRunning.value == true) return
        toast("Finding a working server, please wait")
        mainViewModel.testAllRealPing()
        lifecycleScope.launch(Dispatchers.Main) {
            var best: String? = null
            var waited = 0
            while (waited < 60 && (waited < 15 || best == null)) {
                delay(3000L)
                waited += 3
                best = mainViewModel.serversCache.map { it.guid }
                    .map { it to (%(P)s.decodeServerAffiliationInfo(it)?.testDelayMillis ?: 0L) }
                    .filter { it.second > 0L }
                    .minByOrNull { it.second }?.first
            }
            val chosen = best
            if (chosen == null) {
                toast("No working server found")
            } else {
                %(P)s.setSelectServer(chosen)
                adapter.notifyDataSetChanged()
                binding.fab.performClick()
            }
        }
    }

    private fun startV2Ray() {''' % {'P': P})

# big centred button
import xml.etree.ElementTree as E
A = '{http://schemas.android.com/apk/res/android}'
B = '{http://schemas.android.com/apk/res-auto}'
E.register_namespace('android', A[1:-1])
E.register_namespace('app', B[1:-1])
E.register_namespace('tools', 'http://schemas.android.com/tools')
path = root + 'res/layout/activity_main.xml'
tree = E.parse(path)
parents = {c: p for p in tree.iter() for c in p}
fab = next(e for e in tree.iter() if e.get(A + 'id') == '@+id/fab')
fab.set(B + 'fabCustomSize', '96dp')
fab.set(B + 'maxImageSize', '48dp')
box = parents[fab]
box.set(A + 'layout_gravity', 'bottom|center_horizontal')
box.attrib.pop(A + 'layout_marginEnd', None)
tree.write(path)
