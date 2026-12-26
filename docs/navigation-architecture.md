# Native navigation boundary

`MISSASI.navigation.NavigationService` is an offline-first policy boundary. It tracks GNSS coordinates, fix freshness, route intent, and avoidances without importing a map renderer, routing engine, cloud geocoder, or internet requirement.

A future adapter may connect MapLibre Native, Valhalla, gpsd, or another selected stack. It must preserve explicit `NO_FIX`, `VALID`, and `STALE` states, reject incomplete coordinates, and keep essential navigation available when network services and the optional AI computer are unavailable.

The current implementation is a software contract only. It does not contain map data, route calculation, spoken directions, or GPS hardware integration. `offline_navigation` remains unverified at E0.
