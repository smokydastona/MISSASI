package com.MISSASI.companion

import android.content.Context
import android.content.SharedPreferences
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import com.MISSASI.gateway.CredentialStore
import com.MISSASI.gateway.Credentials
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** Credentials live only in Keystore-encrypted preferences; failure to open them means "not paired". */
class EncryptedCredentialStore(private val prefs: SharedPreferences) : CredentialStore {
    override fun load(): Credentials? {
        val host = prefs.getString("host", null) ?: return null
        return Credentials(
            host,
            prefs.getInt("port", 0),
            prefs.getString("fingerprint", null) ?: return null,
            prefs.getString("device_id", null) ?: return null,
            prefs.getString("access", null) ?: return null,
            prefs.getLong("access_expires", 0),
            prefs.getString("refresh", null) ?: return null,
        )
    }

    override fun save(credentials: Credentials) {
        viewModelScope.launch {
            withContext(Dispatchers.IO) {
                check(
                    prefs.edit()
                        .putString("host", credentials.host)
                        .putInt("port", credentials.port)
                        .putString("fingerprint", credentials.fingerprint)
                        .putString("device_id", credentials.deviceId)
                        .putString("access", credentials.accessToken)
                        .putLong("access_expires", credentials.accessExpiresAtMillis)
                        .putString("refresh", credentials.refreshToken)
                        .apply(),
                ) { "credential write failed" }
            }
        }
    }

    override fun clear() {
        viewModelScope.launch {
            withContext(Dispatchers.IO) {
                prefs.edit().clear().apply()
            }
        }
    }

    companion object {
        fun create(context: Context): EncryptedCredentialStore {
            return try {
                val master = MasterKey.Builder(context).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
                EncryptedCredentialStore(
                    EncryptedSharedPreferences.create(
                        context, "MISSASI_credentials", master,
                        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
                        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM,
                    ),
                )
            } catch (_: Exception) {
                // Keystore or encrypted-preferences initialization failed:
                // treat the app as unpaired rather than crashing at startup.
                emptyStore(context)
            }
        }

        private fun emptyStore(context: Context): EncryptedCredentialStore {
            return try {
                val master = MasterKey.Builder(context).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
                EncryptedCredentialStore(
                    EncryptedSharedPreferences.create(
                        context, "MISSASI_credentials_fallback", master,
                        EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
                        EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM,
                    ),
                )
            } catch (_: Exception) {
                // Last resort: no persistent credentials at all.
                EncryptedCredentialStore(mapPrefs)
            }
        }

        private val mapPrefs: SharedPreferences = object : SharedPreferences {
            override fun getAll(): Map<String, ?> = emptyMap()
            override fun getString(key: String, defValue: String?): String? = null
            override fun getStringSet(key: String, defValue: Set<String>?): Set<String>? = null
            override fun getInt(key: String, defValue: Int): Int = defValue
            override fun getLong(key: String, defValue: Long): Long = defValue
            override fun getFloat(key: String, defValue: Float): Float = defValue
            override fun getBoolean(key: String, defValue: Boolean): Boolean = defValue
            override fun contains(key: String): Boolean = false
            override fun edit(): SharedPreferences.Editor = object : SharedPreferences.Editor {
                override fun putString(key: String, value: String): SharedPreferences.Editor = this
                override fun putStringSet(key: String, values: Set<String>): SharedPreferences.Editor = this
                override fun putInt(key: String, value: Int): SharedPreferences.Editor = this
                override fun putLong(key: String, value: Long): SharedPreferences.Editor = this
                override fun putFloat(key: String, value: Float): SharedPreferences.Editor = this
                override fun putBoolean(key: String, value: Boolean): SharedPreferences.Editor = this
                override fun remove(key: String): SharedPreferences.Editor = this
                override fun clear(): SharedPreferences.Editor = this
                override fun commit(): Boolean = true
                override fun apply() {}
            }
            override fun registerOnSharedPreferenceChangeListener(listener: SharedPreferences.OnSharedPreferenceChangeListener) {}
            override fun unregisterOnSharedPreferenceChangeListener(listener: SharedPreferences.OnSharedPreferenceChangeListener) {}
        }
    }
}
