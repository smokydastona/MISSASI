package com.MISSASI.companion

import android.content.ActivityNotFoundException
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.speech.RecognizerIntent
import android.speech.tts.TextToSpeech
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.viewModels
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Surface
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.TextButton
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.ui.graphics.Color
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.journeyapps.barcodescanner.ScanContract
import com.journeyapps.barcodescanner.ScanOptions
import com.MISSASI.gateway.LiveState
import com.MISSASI.gateway.PairingProgress
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive

class MainActivity : ComponentActivity() {
    private val model: AppModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MISSASITheme { MISSASIApp(model) } }
    }

    override fun onStart() { super.onStart(); model.foreground(true) }
    override fun onStop() { super.onStop(); model.foreground(false) }
}

private val PigletPink = Color(0xFFFFB6D5)
private val SassyPink = Color(0xFFFF4FA3)
private val NeonMagenta = Color(0xFFE92789)
private val RoyalViolet = Color(0xFF9271E8)
private val Midnight = Color(0xFF101222)
private val DeepPlum = Color(0xFF35132F)
private val GlassNavy = Color(0xFF242940)
private val SoftWhite = Color(0xFFFFF4FA)
private val SuccessGreen = Color(0xFF42D99B)
private val WarningGold = Color(0xFFFFBF47)

// Miss Sassy mascot — canonical pink piglet with signature headphones.
// Vector placeholder rendered in Compose; replaced with rendered MISSASI assets
// from MISSASI/assets/master/ when the production artwork pipeline is complete.
// Always placed non-obstructively outside critical content area.
@Composable
fun MissSassy(
    mood: String = "idle",
    size: Dp = 48.dp,
    modifier: Modifier = Modifier
) {
    val scale = size / 48.dp
    Box(modifier = modifier.size(size)) {
        // Shadow
        Box(
            modifier = Modifier
                .align(Alignment.BottomCenter)
                .offset(x = 2.dp * scale, y = 4.dp * scale)
                .size(34.dp * scale, 6.dp * scale)
                .clip(RoundedCornerShape(3.dp))
                .background(Color(0x80000000))
        )
        // Body
        Box(
            modifier = Modifier
                .align(Alignment.BottomCenter)
                .offset(y = 4.dp * scale)
                .size(28.dp * scale, 18.dp * scale)
                .clip(RoundedCornerShape(14.dp))
                .background(Color(0xFFFFC8DD))
        )
        // Head
        Box(
            modifier = Modifier
                .align(Alignment.Center)
                .size(40.dp * scale, 32.dp * scale)
                .clip(RoundedCornerShape(20.dp))
                .background(Color(0xFFFFC8DD))
        )
        // Ears
        Box(
            modifier = Modifier.align(Alignment.TopStart).offset(x = 2.dp * scale, y = 2.dp * scale)
                .size(10.dp * scale, 14.dp * scale)
                .clip(RoundedCornerShape(5.dp))
                .background(Color(0xFFEF83B8))
        )
        Box(
            modifier = Modifier.align(Alignment.TopEnd).offset(x = 2.dp * scale, y = 2.dp * scale)
                .size(10.dp * scale, 14.dp * scale)
                .clip(RoundedCornerShape(5.dp))
                .background(Color(0xFFEF83B8))
        )
        // Eyes
        Box(
            modifier = Modifier.align(Alignment.Center).offset(x = -8.dp * scale, y = -6.dp * scale)
                .size(4.dp * scale, 6.dp * scale)
                .clip(RoundedCornerShape(2.dp))
                .background(Color(0xFF351B39))
        )
        Box(
            modifier = Modifier.align(Alignment.Center).offset(x = 8.dp * scale, y = -6.dp * scale)
                .size(4.dp * scale, 6.dp * scale)
                .clip(RoundedCornerShape(2.dp))
                .background(Color(0xFF351B39))
        )
        // Snout
        Box(
            modifier = Modifier.align(Alignment.Center).offset(y = 4.dp * scale)
                .size(16.dp * scale, 10.dp * scale)
                .clip(RoundedCornerShape(8.dp))
                .background(Color(0xFFFFD7E8))
        )
        // Signature headphones (always present)
        Box(
            modifier = Modifier.align(Alignment.TopCenter).offset(y = -4.dp * scale)
                .size(2.dp * scale, 10.dp * scale)
                .background(Color(0xFFFFB6D9))
        )
        Box(
            modifier = Modifier.align(Alignment.TopCenter).offset(y = -8.dp * scale)
                .size(34.dp * scale, 4.dp * scale)
                .clip(RoundedCornerShape(2.dp))
                .background(Color(0xFFFFB6D9))
        )
        Box(
            modifier = Modifier.align(Alignment.TopStart).offset(x = -14.dp * scale, y = -2.dp * scale)
                .size(6.dp * scale, 6.dp * scale)
                .clip(RoundedCornerShape(3.dp))
                .background(Color(0xFFFFB6D9))
        )
        Box(
            modifier = Modifier.align(Alignment.TopEnd).offset(x = 14.dp * scale, y = -2.dp * scale)
                .size(6.dp * scale, 6.dp * scale)
                .clip(RoundedCornerShape(3.dp))
                .background(Color(0xFFFFB6D9))
        )
    }
}

@Composable
fun MISSASITheme(content: @Composable () -> Unit) {
    val dark = isSystemInDarkTheme()
    val scheme = if (dark) {
        darkColorScheme(
            primary = SassyPink,
            onPrimary = DeepPlum,
            secondary = RoyalViolet,
            onSecondary = SoftWhite,
            tertiary = PigletPink,
            background = Midnight,
            onBackground = SoftWhite,
            surface = GlassNavy,
            onSurface = SoftWhite,
            surfaceVariant = DeepPlum,
            onSurfaceVariant = PigletPink,
            error = Color(0xFFFF525F),
            onError = SoftWhite,
        )
    } else {
        lightColorScheme(
            primary = NeonMagenta,
            onPrimary = SoftWhite,
            secondary = RoyalViolet,
            onSecondary = SoftWhite,
            tertiary = NeonMagenta,
            background = SoftWhite,
            onBackground = DeepPlum,
            surface = Color(0xFFF4E6F6),
            onSurface = DeepPlum,
            surfaceVariant = PigletPink.copy(alpha = .35f),
            onSurfaceVariant = DeepPlum,
            error = Color(0xFFB3261E),
            onError = SoftWhite,
        )
    }
    MaterialTheme(colorScheme = scheme, content = content)
}

private enum class Tab(val label: String) { Status("Status"), Health("Health"), Assistant("Assistant"), Diagnostics("Diagnostics"), Recovery("Recovery"), More("More") }

@Composable
fun MISSASIApp(model: AppModel) {
    val ui by model.ui.collectAsState()
    when (val screen = ui.screen) {
        Screen.Unpaired -> PairingScreen(ui, model)
        is Screen.Pairing -> WaitingScreen(screen, model)
        Screen.Paired -> PairedScreen(model)
    }
}

@Composable
private fun PairingScreen(ui: Ui, model: AppModel) {
    var manual by rememberSaveable { mutableStateOf("") }
    var name by rememberSaveable { mutableStateOf(Build.MODEL ?: "Android") }
    val scan = rememberLauncherForActivityResult(ScanContract()) { result ->
        result.contents?.let { model.pairFromUri(it, name) }
    }
    Scaffold { pad ->
        Column(Modifier.padding(pad).padding(20.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Pair with a MISSASI gateway", style = MaterialTheme.typography.headlineSmall)
            Text("On the Raspberry Pi run: MISSASI-devices pair  -- then scan the QR code. An administrator must approve this device.")
            ui.error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
            OutlinedTextField(name, { name = it }, label = { Text("Device name") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            Button(onClick = {
                scan.launch(ScanOptions().setDesiredBarcodeFormats(ScanOptions.QR_CODE).setPrompt("Scan the MISSASI pairing QR").setBeepEnabled(false))
            }, modifier = Modifier.fillMaxWidth()) { Text("Scan QR code") }
            OutlinedTextField(manual, { manual = it }, label = { Text("or paste MISSASI://pair?d=…") }, modifier = Modifier.fillMaxWidth())
            OutlinedButton(onClick = { model.pairFromUri(manual, name) }, enabled = manual.isNotBlank(), modifier = Modifier.fillMaxWidth()) { Text("Pair") }
        }
    }
}

@Composable
private fun WaitingScreen(screen: Screen.Pairing, model: AppModel) {
    Scaffold { pad ->
        Column(Modifier.padding(pad).padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
            CircularProgressIndicator()
            Text(
                when (screen.progress) {
                    PairingProgress.AwaitingApproval -> "Waiting for the administrator to approve this device (MISSASI-devices approve)."
                    else -> "Contacting gateway and verifying its certificate…"
                },
                style = MaterialTheme.typography.titleMedium,
            )
            OutlinedButton(onClick = model::cancelPairing) { Text("Cancel") }
        }
    }
}

@Composable
private fun PairedScreen(model: AppModel) {
    var tab by rememberSaveable { mutableStateOf(Tab.Status) }
    val live by model.live.collectAsState()
    val ui by model.ui.collectAsState()
    val mood = when (tab) {
        Tab.Status -> "idle"
        Tab.Health -> "listening"
        Tab.Assistant -> "listening"
        Tab.Diagnostics -> "warning"
        Tab.Recovery -> "recovery"
        Tab.More -> "idle"
    }
    Scaffold(bottomBar = {
        NavigationBar {
            Tab.values().forEach { t -> NavigationBarItem(selected = tab == t, onClick = { tab = t }, icon = {}, label = { Text(t.label) }) }
        }
    }) { pad ->
        Column(Modifier.padding(pad).padding(16.dp).fillMaxSize().verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text("MISSASI Companion", style = MaterialTheme.typography.headlineSmall)
                MissSassy(mood = mood, size = 40.dp)
            }
            ConnectionBanner(live)
            val state = (live as? LiveState.Live)?.snapshot?.state ?: (live as? LiveState.Disconnected)?.lastKnown?.state
            when (tab) {
                Tab.Status -> {
                    Section("Gateway", listOf("Address" to (ui.gateway ?: "-"), "Device" to (ui.deviceId ?: "-")))
                    (live as? LiveState.Live)?.let { Section("Stream", listOf("Last sequence" to it.lastSequence.toString(), "Resumed" to it.resumed.toString())) }
                }
                Tab.Health -> Scope("System health", state?.get("status"), null)
                Tab.Assistant -> AssistantTab(model, ui, live)
                Tab.Diagnostics -> More(model, ui, state?.get("media"))
                Tab.Recovery -> {
                    OutlinedButton(onClick = model::reconnect, modifier = Modifier.fillMaxWidth()) { Text("Reconnect now") }
                    OutlinedButton(onClick = model::unpair, modifier = Modifier.fillMaxWidth()) { Text("Forget this gateway on this device") }
                    Text("Forgetting is local only. Ask the administrator to revoke the device on the gateway.", style = MaterialTheme.typography.bodySmall)
                }
                Tab.More -> More(model, ui, state?.get("media"))
            }
        }
    }
}

@Composable
private fun GlassSurface(
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit,
) {
    Surface(
        modifier = modifier,
        shape = RoundedCornerShape(22.dp),
        color = MaterialTheme.colorScheme.surface.copy(alpha = 0.86f),
        contentColor = MaterialTheme.colorScheme.onSurface,
        tonalElevation = 4.dp,
        shadowElevation = 2.dp,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.primary.copy(alpha = 0.28f)),
        content = content,
    )
}

@Composable
private fun ConnectionBanner(live: LiveState) {
    val (text, error) = when (live) {
        LiveState.Idle -> "Not connected" to false
        is LiveState.Connecting -> "Connecting (attempt ${live.attempt})…" to false
        is LiveState.Live -> (if (live.resumed) "Live, resumed" else "Live") to false
        is LiveState.Disconnected -> "Disconnected: ${live.reason}. Showing last known data. Retrying." to true
        is LiveState.RemoteDenied -> "Remote access is disabled for this device." to true
        LiveState.Revoked -> "Device revoked" to true
    }
    GlassSurface(Modifier.fillMaxWidth()) { Text(text, Modifier.padding(12.dp), color = if (error) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurface) }
}

@Composable
private fun Section(title: String, rows: List<Pair<String, String>>) {
    GlassSurface(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Text(title, style = MaterialTheme.typography.titleMedium)
            if (rows.isEmpty()) Text("No data")
            rows.forEach { (k, v) -> Row(horizontalArrangement = Arrangement.SpaceBetween, modifier = Modifier.fillMaxWidth()) { Text(k); Text(v) } }
        }
    }
}

private fun flatten(value: kotlinx.serialization.json.JsonElement?, prefix: String = ""): List<Pair<String, String>> = when (value) {
    null -> emptyList()
    is JsonObject -> value.flatMap { (k, v) -> flatten(v, if (prefix.isEmpty()) k else "$prefix.$k") }
    is JsonPrimitive -> listOf(prefix to value.content)
    else -> listOf(prefix to value.toString())
}

@Composable
private fun Scope(title: String, data: kotlinx.serialization.json.JsonElement?, unavailable: String?) {
    if (data == null) Section(title, listOf("State" to "Not provided by the gateway (scope not granted or not connected)"))
    else Section(title, flatten(data))
    unavailable?.let { GlassSurface(Modifier.fillMaxWidth()) { Text(it, Modifier.padding(12.dp)) } }
}

@Composable
private fun More(model: AppModel, ui: Ui, media: kotlinx.serialization.json.JsonElement?) {
    Scope("Media", media, "Browsing, download and playback are unavailable until the camera protocol is verified.")
    val wg = ui.wireGuard
    Section(
        "Remote connectivity (WireGuard)",
        if (wg == null) listOf("State" to (ui.wireGuardNote ?: "Checking…"))
        else listOf("Tunnel address" to wg.address, "Gateway" to wg.gatewayAddress, "Port" to wg.listenPort.toString()),
    )
    Section("This device", listOf("Device ID" to (ui.deviceId ?: "-"), "Key" to "Android Keystore, P-256, non-exportable"))
    Section("Camera network probe", listOf("Read-only" to "Lists open TCP ports on the Wi-Fi gateway you are joined to (the camera's hotspot) and what they answer. Observations only; it does not control the camera.") + (ui.probeReport?.lines()?.filter { it.isNotBlank() }?.map { "•" to it } ?: emptyList()))
    OutlinedButton(onClick = model::probeCamera, enabled = !ui.probeBusy, modifier = Modifier.fillMaxWidth()) { Text(if (ui.probeBusy) "Probing…" else "Probe camera network") }
    Section("Diagnostics", ui.log.takeLast(15).map { "•" to it })
    OutlinedButton(onClick = model::reconnect, modifier = Modifier.fillMaxWidth()) { Text("Reconnect now") }
    OutlinedButton(onClick = model::unpair, modifier = Modifier.fillMaxWidth()) { Text("Forget this gateway on this device") }
    Text("Forgetting is local only. Ask the administrator to revoke the device on the gateway.", style = MaterialTheme.typography.bodySmall)
}

@Composable
private fun PiTab(model: AppModel, ui: Ui) {
    LaunchedEffect(Unit) { model.refreshServices() }
    GlassSurface(Modifier.fillMaxWidth()) {
        Text(
            "Service management uses a fixed list on the Pi. Restarting never touches the dashcam's own recording. Pi Desktop, files, packages, network and power controls are not available yet.",
            Modifier.padding(12.dp),
        )
    }
    ui.opsNote?.let { GlassSurface(Modifier.fillMaxWidth()) { Text(it, Modifier.padding(12.dp), color = MaterialTheme.colorScheme.error) } }
    if (ui.services.isEmpty()) Section("Services", listOf("State" to "No data"))
    ui.services.forEach { (unit, state) ->
        Section(unit, listOf("State" to state))
        OutlinedButton(onClick = { model.requestRestart(unit) }, modifier = Modifier.fillMaxWidth()) { Text("Restart $unit") }
    }
    OutlinedButton(onClick = model::refreshServices, modifier = Modifier.fillMaxWidth()) { Text("Refresh") }
    ui.pendingRestart?.let { pending ->
        AlertDialog(
            onDismissRequest = model::cancelRestart,
            title = { Text("Restart ${pending.unit}?") },
            text = { Text("The service will stop and start again. This is recorded in the Pi's audit log.") },
            confirmButton = { TextButton(onClick = model::confirmRestart) { Text("Restart") } },
            dismissButton = { TextButton(onClick = model::cancelRestart) { Text("Cancel") } },
        )
    }
}

@Composable
private fun AssistantTab(model: AppModel, ui: Ui, live: LiveState) {
    var text by rememberSaveable { mutableStateOf("") }
    val reachable = com.MISSASI.gateway.LocalHelper.assistantReachable(live)
    val context = LocalContext.current
    var speakReplies by rememberSaveable { mutableStateOf(false) }
    var voiceNote by remember { mutableStateOf<String?>(null) }
    var ttsReady by remember { mutableStateOf(false) }
    val tts = remember {
        var engine: TextToSpeech? = null
        engine = TextToSpeech(context) { status -> ttsReady = status == TextToSpeech.SUCCESS }
        engine
    }
    DisposableEffect(Unit) { onDispose { tts.shutdown() } }
    LaunchedEffect(ui.chat.size, speakReplies, ttsReady) {
        val last = ui.chat.lastOrNull()
        if (speakReplies && ttsReady && last != null && last.first == "MISSASI") {
            tts.speak(last.second, TextToSpeech.QUEUE_FLUSH, null, "MISSASI-reply")
        }
    }
    val recognize = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        val heard = result.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull()
        if (heard.isNullOrBlank()) voiceNote = "Nothing was heard." else { voiceNote = null; text = heard }
    }
    GlassSurface(Modifier.fillMaxWidth()) {
        Text(
            if (reachable) "Connected to MISSASI. Ask for setup help or troubleshooting. Actions are never run from the phone."
            else com.MISSASI.gateway.LocalHelper.explain(true, live),
            Modifier.padding(12.dp),
        )
    }
    ui.chat.forEach { (who, message) -> Section(who, listOf("" to message)) }
    OutlinedTextField(value = text, onValueChange = { text = it }, label = { Text("Ask MISSASI") }, modifier = Modifier.fillMaxWidth())
    Button(
        onClick = { model.ask(text); text = "" },
        enabled = reachable && !ui.assistantBusy && text.isNotBlank(),
        modifier = Modifier.fillMaxWidth(),
    ) { Text(if (ui.assistantBusy) "Thinking…" else "Send") }
    OutlinedButton(
        onClick = {
            val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                .putExtra(RecognizerIntent.EXTRA_PROMPT, "Ask MISSASI")
            try {
                recognize.launch(intent)
            } catch (e: ActivityNotFoundException) {
                voiceNote = "This phone has no speech recognizer installed. Type your question instead."
            }
        },
        enabled = reachable && !ui.assistantBusy,
        modifier = Modifier.fillMaxWidth(),
    ) { Text("Speak (fills the box; review, then Send)") }
    voiceNote?.let { Text(it) }
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        Text(if (ttsReady) "Read replies aloud" else "Read replies aloud (no text-to-speech engine)")
        Switch(checked = speakReplies && ttsReady, onCheckedChange = { speakReplies = it }, enabled = ttsReady)
    }
    OutlinedButton(onClick = model::fetchMISSASILogs, enabled = reachable, modifier = Modifier.fillMaxWidth()) { Text("Fetch MISSASI logs") }
    OutlinedButton(onClick = model::uploadLogs, enabled = reachable, modifier = Modifier.fillMaxWidth()) { Text("Send this phone's logs to MISSASI") }
    if (ui.MISSASILogs.isNotEmpty()) Section("MISSASI logs", ui.MISSASILogs.takeLast(20).map { "•" to it })
}
