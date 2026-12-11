# Pulse — Sürümlü Uygulama Planı

> Bu dosya `AGENTS.md` uygulama sözleşmesinin yürütülebilir iş listesidir.
> Kaynak dosyanın yerine geçmez; çelişki halinde `AGENTS.md` geçerlidir.
>
> Başlangıç tarihi: 2026-11-07  
> Genel durum: Deneysel geliştirme  
> Son doğrulanan geliştirme fazı: Faz 8 — `v0.8.0` hedefi, 2026-12-05
>
> Sıradaki geliştirme fazı: Faz 9 — `v0.9.0`, gelişmiş metrics

## 1. Takip kuralları

### Durum işaretleri

- `[ ]` Başlanmadı.
- `[~]` Devam ediyor. Bu işaret kullanıldığında aynı satıra kısa durum ve engel yazılır.
- `[x]` Kanıtla tamamlandı.
- `[-]` Kapsam dışı veya ertelendi. Gerekçe ve hedef sürüm zorunludur.
- `[!]` Engel var. Engel, denenen komut ve gereken karar yazılmadan bırakılmaz.

### Bir işin tamamlanma şartı

Bir madde yalnızca kaynak dosyası oluşturulduğu için `[x]` yapılamaz. İlgili olduğu ölçüde aşağıdakilerin tümü sağlanmalıdır:

1. Açık ve tipli kamu sözleşmesi belgelenmiş olmalı.
2. Sabitlenmiş NOX derleyicisiyle derlenmeli ve type-check geçmeli.
3. Başarı, hata ve sınır davranışı testleri geçmeli.
4. Gizlilik ve kaynak sınırları uygulanmış olmalı.
5. Eşzamanlılık, iptal, flush ve shutdown davranışı test edilmiş olmalı.
6. Protokol/exporter iddiası bağımsız araç veya gerçek servisle doğrulanmalı.
7. QBE/LLVM ve platform sonucu doğru biçimde `PASS`, `FAIL`, `SKIPPED` veya `UNSUPPORTED` yazılmalı.
8. Dokümantasyon, örnek, standart matrisi ve changelog güncellenmiş olmalı.
9. Bilinen eksik veya placeholder gizlenmemeli.

### Sürüm kapısı

- Bir sürümün bütün zorunlu maddeleri ve çıkış kapısı tamamlanmadan sonraki sürümün üretim koduna geçilmez.
- Sonraki faz için araştırma/spike yapılabilir; fakat deneysel sonuç kamu API'si veya destek iddiası sayılmaz.
- Her sürüm sonunda bu dosyadaki kanıt kaydı doldurulur.
- Yeni bulunan her NOX kusuru veya capability sınırı, workaround uygulanmadan önce `docs/nox-limitations.md` kaydına eklenir; workaround upstream kaydı kapatmaz.
- `v1.0.0` öncesi API'ler kararsızdır. Yine de her kırıcı değişiklik `CHANGELOG.md` içinde açıkça belirtilir.
- Yayınlanmış tag veya artefakt değiştirilmez; düzeltme yeni patch sürümü olur.
- Kırmızı CI, zayıflatılmış test, sahte benchmark veya çalıştırılmamış testi `PASS` saymak sürüm engelidir.

## 2. Başlangıç fotoğrafı

### Doğrulananlar

- [x] Depodaki 1.031 satırlık `AGENTS.md` bütünüyle okundu ve ana sözleşme olarak kabul edildi.
- [x] Depo envanteri çıkarıldı: başlangıçta yalnızca `AGENTS.md` bulunuyordu.
- [x] Çalışma dizininin henüz bir Git deposu olmadığı doğrulandı.
- [x] Sistem derleyicisi değiştirilmeden bırakıldı (`noxc 2.1.52`); yayınlanmış `2.1.64` resmî arşivi izole geçici dizinde denetlendi.
- [x] Yerel platform kaydedildi: macOS ARM64.
- [x] Upstream NOX deposu ve güncel `main` adayı incelendi.
- [x] Yayınlanmış upstream SHA kaydedildi: `be3458c332c8234baa8f3f8ac2ae9601db24321e` (`v2.1.64`).
- [x] Upstream kaynakta `nox.time.instant_now()`, `Instant.elapsed_ms()`, `nox.time.now_ms()` ve `nox.http.request(...)` yüzeyleri görüldü.

### Henüz tamamlanmayan denetimler

- [x] Upstream SHA `be3458c332c8234baa8f3f8ac2ae9601db24321e`, Pulse baseline kaynağı olarak seçildi; exact-tag changelog incelendi ve QBE/LLVM smoke/Phase 1 testleri geçti.
- [x] İzole `noxc 2.1.64` ikilisi `noxc version --build-info` ile exact source commit'e eşlendi; archive ve binary SHA-256 kaydedildi.
- [x] Aynı 10 smoke dosyası QBE ve LLVM için check/test/build/run adımlarıyla geçti.
- [x] `spawn`, kanal, cancellation, atomik, açık thread, `TaskLocal` fiber izolasyonu ve QBE/LLVM transfer farkları runtime/compile matrisiyle doğrulandı.
- [x] `str`, `nox.bytes` ve loopback HTTP POST/response NUL/high-byte ikili veriyi iki backend'de koruyor; gerçek OTLP protobuf conformance Faz 7'de ayrı kapı.
- [x] TLS reddi, redirect, response header, gzip ve HTTP durum/hata yüzeyleri iki backend'de doğrulandı; trusted-chain/hostname matrisi ayrı açık iş.
- [x] OpenTelemetry, OTLP, W3C Trace Context, W3C Baggage ve Prometheus text sürümleri `docs/standards-matrix.md` içinde sabitlendi; OpenMetrics ertelendi.

### Kaynaklar

- NOX upstream: <https://github.com/mburakmmm/nox-lang>
- İncelenen yayın commit'i: <https://github.com/mburakmmm/nox-lang/commit/be3458c332c8234baa8f3f8ac2ae9601db24321e>
- OpenTelemetry specifications: <https://github.com/open-telemetry/opentelemetry-specification>
- OTLP protocol: <https://github.com/open-telemetry/opentelemetry-proto>
- W3C Trace Context: <https://www.w3.org/TR/trace-context/>
- W3C Baggage: <https://www.w3.org/TR/baggage/>

## 3. Değişmez mimari kararlar

- [x] Kamu API'si tipli NOX olacak; Python davranışları varsayılmayacak.
- [x] `pulse/core` hiçbir framework veya exporter sağlayıcısına bağımlı olmayacak.
- [x] API ile SDK/uygulama katmanı ayrılacak; güvenli no-op sağlayıcılar bulunacak.
- [x] Temel context modeli açıkça taşınan, değişmez `TelemetryContext` olacak.
- [x] Kanıtlanmış task-local desteği olmadan global `current_span` yapılmayacak.
- [x] Süre ölçümü monotonik saatle, OTLP olay zamanı duvar saatiyle yapılacak.
- [x] OTLP desteği ancak gerçek protobuf ve gerçek Collector uyumluluğuyla ilan edilecek.
- [x] Prometheus exporter OTLP'nin bir görünümü değil, bağımsız birinci sınıf reader/exporter olacak.
- [x] Obsidian loglamanın sahibi olmaya devam edecek; Pulse yalnızca küçük ve opsiyonel correlation snapshot'ı verecek.
- [x] Kuyruk, cardinality, attribute, payload, retry ve shutdown süreleri her zaman sonlu olacak.
- [x] Hassas veri enqueue edilmeden önce elenecek veya redakte edilecek.
- [x] QBE cooperative ve LLVM multi-worker farkları ayrı ayrı test edilmeden thread-safe iddiası yapılmayacak.
- [x] NOX private ABI'si ve `__nox_*` sembolleri kullanılmayacak.

## 4. Sürüm haritası

| Sürüm | AGENTS fazı | Sonuç | Üst seviye kapı |
|---|---:|---|---|
| `v0.0.1` | 0 | Depo, compiler ve standart temeli | QBE + LLVM smoke |
| `v0.1.0` | 1 | Ortak veri modeli ve no-op API | Deterministik primitive testleri |
| `v0.2.0` | 2 | Metrics core | Matematik, cardinality, concurrency |
| `v0.3.0` | 3 | Prometheus MVP | Dış parser + gerçek scrape |
| `v0.4.0` | 4 | Tracing core | Span lifecycle ve hierarchy |
| `v0.5.0` | 5 | W3C propagation | Resmî fixture + isolation |
| `v0.6.0` | 6 | Sampling ve processors | Bounded queue + doğru shutdown |
| `v0.7.0` | 7 | OTLP mapping/protobuf | Bağımsız decoder |
| `v0.8.0` | 8 | OTLP/HTTP traces + metrics | Gerçek Collector |
| `v0.9.0` | 9 | Gelişmiş metrics | Reader/temporality bağımsızlığı |
| `v0.10.0` | 10 | Obsidian bridge | Opsiyonellik + döngüsüzlük |
| `v0.11.0` | 11 | Ekosistem adapter'ları | Gerçek multi-hop trace |
| `v0.12.0` | 12 | Güvenilirlik ve performans | Stress, leak, ölçülmüş bütçeler |
| `v0.13.0` | 13 | Release candidate | Tam conformance ve platform CI |
| `v1.0.0` | Final | Stabil kamu sözleşmesi | Tüm iddialar kanıtlı, P0/P1 yok |

Milestone'lar:

- `v0.3.0`: **MVP A** — Prometheus tarzı gerçek metrics.
- `v0.6.0`: **MVP B** — tracing, propagation, sampling ve bounded processing.
- `v0.10.0`: **OpenTelemetry beta** — gerçek OTLP traces/metrics ve Obsidian correlation.
- `v0.13.0`: **Stable candidate**.

## 5. Sürümlü iş listesi

### `v0.0.1` — Faz 0: depo, derleyici ve standart denetimi

Amaç: Hiçbir kamu API'si tasarlamadan önce gerçek NOX yeteneklerini ve protokol sürümlerini kanıtlamak.

Bağımlılık: Yok.  
Durum: Yerel faz kapısı ve dört hedefli uzak core CI kapısı geçti.

#### Depo ve paket temeli

- [x] Git deposunu güvenli biçimde `main` branch'iyle başlat. Remote henüz yapılandırılmadı.
- [x] Gerçek NOX paket kurallarına göre `nox.json` üret; varsayılan scaffold geçici dizinde incelendi.
- [x] `nox.lock` üretim ve tekrar üretilebilirlik davranışını doğrula: boş dependency listesi lock üretmiyor; downstream probe exact SHA'yı doğruluyor.
- [x] Profesyonel capability matrisi, quick start, mimari, doğrulama ve roadmap içeren `README.md`; `CHANGELOG.md` ve `.gitignore` oluştur.
- [x] MIT `LICENSE` oluştur; lisans kararı ve telif sahibi proje kökünde kaydedildi.
- [x] Önerilen dizinleri yalnızca ihtiyaç oldukça oluştur; boş mimari klasörleri özellik kanıtı sayma.
- [x] `CONTRIBUTING.md`, `SECURITY.md`, `SUPPORT.md`, `CODE_OF_CONDUCT.md`, CODEOWNERS, PR/issue şablonları ve Dependabot yapılandırmasını ekle.
- [x] Kamu `api` ile SDK/internal katmanının kök modül yerleşimini ADR-0001 ile kararlaştır.
- [x] Framework adapter'larının leaf package olmasını ve `api/core` ters bağımlılıklarını `scripts/check-import-boundaries.sh` CI kapısıyla güvenceye al.

#### NOX capability audit

- [x] Pulse baseline'ı yayınlanmış NOX `2.1.64` ve kaynak SHA `be3458c332c8234baa8f3f8ac2ae9601db24321e` olarak yükseltildi; sistem kurulumu değişmedi.
- [x] Derleyici binary/release/SHA eşleşmesini kaydet: build-info exact commit'i doğruladı, yerel binary SHA-256 ayrıca kaydedildi.
- [x] `noxc check`, `build`, `run`, `test`, `fmt` komutlarını minimal örneklerle doğrula.
- [x] Aynı smoke paketini `--backend qbe` ve `--backend llvm` ile derle/çalıştır: backend başına 10 test geçti.
- [x] Paket import ve `__init__.nox` davranışını derlenen spike ile doğrula; root-module kararı ADR-0001'e işlendi.
- [x] Class, structural `protocol`, generic function/class, optional, generic enum ve exhaustive `match` sözdizimi doğrulandı; formatter generic tipleri koruyor.
- [x] `int` signed 64-bit wrap/minimum literal ve float Inf/NaN davranışı doğrulandı; NaN self-inequality QBE/LLVM parity regresyonu geçiyor.
- [x] `str` ikili taşıma, gömülü NUL, high byte, byte length, UTF-8 ve `nox.bytes` dönüşümleri doğrulandı; `char_from_byte(0)` artık tek NUL bayt üretiyor.
- [x] `dict` insertion order davranışı test edildi; canonical çıktılarda anahtarların açıkça sıralanması seçildi.
- [x] `nox.time.now_ns()` ve `monotonic_ns()` imza/nonnegative davranışını QBE/LLVM'de doğrula; hedefe göre gerçek çözünürlük sınırını kaydet.
- [x] `nox.crypto.secure_random_hex(n_bytes)` 16/8 byte uzunluk, all-zero reddi ve sıfır/negatif boyutta `CryptoError` davranışını QBE/LLVM'de doğrula.
- [x] `nox.http.request(...)` POST binary body, response binary, header, non-2xx, gzip, timeout ve unsupported-method davranışını QBE/LLVM loopback testiyle doğrula; GET body'nin sessizce atılması `NOX-HTTP-003` olarak kaydedildi.
- [~] Redirect/header ve self-signed TLS reddi iki backend'de doğrulandı; system-trusted başarı ve izole hostname-mismatch matrisi açık.
- [x] `nox.json.as_int`/`number_text` exact int64, `JsonWriter.write_int` fidelity ve quote/newline/NUL escaping davranışı doğrulandı.
- [x] `nox.fs` atomic replace, append/open_append, streaming binary read ve embedded-NUL davranışını QBE/LLVM'de doğrula; path'lerin sandbox/validation olmadan OS'ye iletildiğini kaydet.
- [x] `nox.os.getenv` missing-variable `OsError` davranışını iki backend'de doğrula.
- [x] `spawn`, `await`, `Task[T]`, bounded channel ve cancellation-at-await davranışını iki backend'de doğrula.
- [x] `TaskLocal[T]` fiber izolasyonu, clear, spawn/thread non-inheritance ve backend transfer semantiği doğrulandı; un-cleared değer sızıntısı upstream kayıtlı, explicit context kalıcı baseline.
- [x] `nox.thread.start`, retained join, scalar/atomic/`ThreadChannel` portable yolları ve LLVM-class/TaskLocal ile QBE compile-fail transfer farkları doğrulandı.
- [x] `AtomicInt`/`AtomicBool`, CAS, thread-handle paylaşımı ve tüm join'lerden sonra `free()` sırası iki backend'de doğrulandı.
- [x] Protobuf, gzip, UDP ve gRPC public yetenek matrisini çıkar: public protobuf wire codec, byte bridges, UDP ve gerçek h2c/TLS gRPC client mevcut; protokol conformance iddiaları kendi fazlarında gated.
- [x] Public NNI ile private runtime ABI sınırını mimari belgede kaydet; `__nox_*` ve doğrudan private `noxrt.o` bağını CI'da yasakla. Gelecek public NNI allowlist'i ayrı ADR gerektirir.
- [x] Pulse ile ilgili tüm bulunan NOX kusuru/design limit/capability gap için merkezi `docs/nox-limitations.md`, pazartesi triage sırası ve yeniden doğrulama kapıları oluştur.

#### Standart ve mimari belgeleri

- [x] `docs/compatibility.md`: exact build identity, backend/API smoke, kapatılan limitasyonlar ve kalan fallback matrisi güncellendi; uzak platform/protokol kanıtları ayrı açık işler.
- [x] `docs/standards-matrix.md`: exact OTel `v1.62.0`, OTLP proto `v1.11.1`, semantic conventions `v1.45.0`, W3C ve Prometheus sürümlerini seç.
- [ ] Pinned OTLP `.proto` dosyalarının vendored/generated kopyasını ve checksum manifestini üret.
- [x] `docs/architecture.md`: API/SDK/exporter/adapter katmanları ve dependency direction belgelendi.
- [x] ADR-0001: root-module yerleşimi, açık context ve task-local ekleme koşulları.
- [x] ADR-0003 tarihsel fallback kararı olarak korundu; enum desteği geldikten sonra storage şekli ADR-0006 ile supersede edildi.
- [x] ADR-0002: explicit ownership, join-before-free, synchronous baseline ve QBE cooperative fallback'i.
- [x] ADR-0006: NOX 2.1.64 generic enum/match ile typed telemetry value ve public `nox.protobuf` kullanım kararı; NNI gerekmiyor.
- [x] ADR-0005: count + owned-byte çift kapısı, drop-newest, cardinality/payload/retry/shutdown varsayılanları ve checked memory-budget hesabı.
- [x] `docs/security.md`: default-deny veri sınıfları, redaction sınırı ve threat model başlangıcı.

#### Test ve CI temeli

- [x] ADR-0004: deterministik test clock, sequence ID generator, scripted transport, bounded in-memory sink ve suite sınıflandırması.
- [ ] `tests/unit`, `golden`, `integration`, `conformance`, `concurrency`, `security`, `fuzz`, `benchmarks` koşum biçimini doğrula.
- [x] QBE ve LLVM smoke job'larını checksum-verified NOX release kurulumu ile workflow'a ekle.
- [x] macOS ARM64, Linux x64 ve Linux ARM64 workflow matrisi CI run #7'de core ve capability işleriyle geçti.
- [x] Windows x64 portable core hedefi resmî zip/checksum kurulumu ve iki-backend suite ile CI run #7'de geçti; Unix-only capability auditleri Windows için iddia edilmiyor.
- [x] Downstream dependency alias/package smoke testi ve iki backend'de çalışan `examples/hello_metrics.nox` derleme/çıktı kapısı eklendi.
- [x] CI step summary ve platform belgesinde `SKIPPED`, `UNSUPPORTED` ve `PENDING` durumları başarıdan ayrıldı; OTLP/Prometheus interop çalıştırılmış gibi gösterilmiyor.
- [x] GitHub yayını, profesyonel About açıklaması/konuları ve dört-platform kanıt tamamlandı: Phase 2 reader/exporter/property/privacy/stress/atomic kapıları dahil commit `190d154` için CI run #8'de geçti.

#### Çıkış kapısı

- [x] Sabitlenmiş SHA ile gerçek smoke programı QBE ve LLVM altında geçiyor (10/10).
- [x] Faz 1'de kullanılacak public stdlib yetenekleri için derlenen smoke testi var.
- [x] Eksik yetenekler ve fallback'ler `docs/compatibility.md` içinde açık.
- [x] Standart sürümleri ve protobuf schema kaynağı sabit; vendored schema/checksum Faz 7 teslimi olarak açık.
- [x] CI run #7'de macOS ARM64, Linux x64, Linux ARM64 ve Windows x64 portable core kapıları yeşil; çalıştırılmayan Windows capability auditleri açıkça kapsam dışı.

### `v0.1.0` — Faz 1: ortak telemetry primitives

Amaç: Metrics ve tracing tarafından ortak kullanılan güvenli, değişmez ve sınırlı veri modelini kurmak.

Bağımlılık: `v0.0.1`.

- [x] `TelemetryError`, export/flush/shutdown sonuç tipleri ve hata sınıflandırması.
- [x] `AttributeValue`: bool, int, float, str ve izin verilen homojen array tipleri.
- [x] Attribute key/value/array/count/owned-byte limitleri; drop/reject politikası.
- [x] NaN/Inf ve geçersiz array davranışı.
- [x] Deterministik attribute sıralaması ve defensive array snapshot.
- [x] Hassas anahtar sınıflandırması ve record-boundary öncesi drop; adapter allowlist'leri ilgili adapter fazlarında ayrıca uygulanacak.
- [x] `Resource` ve deterministik merge: explicit > environment > safe defaults.
- [x] `InstrumentationScope`: name, version, schema URL, attributes.
- [x] Clock arayüzü: wall time ve monotonic duration ayrımı; hedefe özgü ns çözünürlük belgesi.
- [x] ID byte/text ayrımı; 16-byte trace, 8-byte span, lowercase hex, all-zero reddi.
- [x] Production secure ID generator ve yalnız testte deterministic generator.
- [x] Merkezi, doğrulanan ve sonlu limits/config tipleri: attribute, event/link/span, histogram boundary, metric cardinality/memory, queue/batch/payload/retry/shutdown.
- [x] Minimal API arayüzleri ile SDK implementation ayrımı: base contracts, no-op sağlayıcılar ve dürüst disabled SDK hazır; recording provider kendi fazında.
- [x] No-op Meter/Tracer provider: importta ağ, worker veya listener yok; kayıt yapmıyor ve parent context'i koruyor.
- [x] Disabled SDK lifecycle ve idempotent initialization/shutdown/flush.
- [x] Typed `PulseConfig` başlangıcı, bounded runtime limits ve redacted config summary.
- [x] Unit/property/golden/security testleri: iki-backend unit, seeded property, default-privacy suite ve canonical attribute golden fixture geçti.
- [x] `docs/api.md`, `docs/telemetry-data-model.md`, changelog güncellemesi.

Çıkış kapısı:

- [x] Integer fidelity, limits, mutation isolation, safe defaults, ID ve clock testleri iki backend'de geçiyor.
- [x] Disabled mode import/record/flush/shutdown yolunda ağ, worker veya listener üretmiyor.
- [x] Kamu API'sinde doğrulanmamış `Any` benzeri kaçış yok.

### `v0.2.0` — Faz 2: metrics core

Amaç: Gerçek ölçümlere dayanan, bounded-cardinality cumulative metrics motoru.

Bağımlılık: `v0.1.0`.

- [x] `MeterProvider`, `Meter`, instrument registry ve scope bağlama. Tek sahipli yol korunuyor. Paylaşılan sağlayıcıda bounded gate ve join sonrası close var.
- [x] Counter: public recording bağlantısı, cumulative bounded series, exact int64 total, overflow ve defensive snapshot iki backend'de geçti.
- [x] UpDownCounter: public recording bağlantısı, signed delta, bounded series ve overflow/underflow davranışı geçti.
- [x] Explicit-boundary Histogram: public recording bağlantısı, finite/strict boundaries, bounded series ve pre-aggregation geçti.
- [x] Exact-boundary kuralı lower bucket inclusive; count/sum/min/max/bucket tutarlılığı iki backend'de geçti.
- [x] Empty histogram min/max'ı açıkça omit ediyor; negatif finite ölçümler kabul, NaN/Inf reddediliyor.
- [x] Instrument name/unit/description doğrulaması: pinned OTel name ABNF, ASCII/63-byte unit ve configurable bounded opaque description.
- [x] Duplicate instrument/conflicting metadata politikası: identical descriptor reuse + first-seen casing; farklı kind/unit/description functional conflict ve diagnostic.
- [x] Attribute series canonical key: sıralı, type-tagged, length-delimited binary kimlik; scalar/array/NUL çakışma testleri geçti.
- [x] Allocation öncesi cardinality limiti: Counter/UpDown/Histogram instrument+provider series/byte kapıları aggregation allocation öncesinde.
- [x] Deterministik `otel.metric.overflow=true` series ve diagnostic counter: üç synchronous instrument storage'ında ölçüm drop/double-count yok.
- [x] Observation saklamak yerine bounded pre-aggregation: scalar ve explicit Histogram her series için yalnız aggregate state tutuyor.
- [x] Cumulative reader snapshot ve tutarlı collection timestamps: injected clock, tek collection timestamp, nondecreasing clamp ve cumulative/no-reset davranışı iki backend'de geçti.
- [x] In-memory metric exporter ve immutable deterministic snapshot: bounded capacity, ingress/egress defensive copy, typed overflow ve idempotent shutdown geçti.
- [x] Console metric exporter: `JsonWriter` ile structured/sanitized çıktı, exact int64, output byte bound ve shutdown davranışı iki backend'de geçti; format OTLP olarak sunulmuyor.
- [x] 10 worker × 1.000 increment acceptance testi: public `nox.atomic` kullanan tek-series hücre QBE ve LLVM'de tam 10.000 üretti; genel provider thread-safety iddiası değildir.
- [x] 100.000 benzersiz untrusted label / 1.000 metric-point hard-bound testi QBE ve LLVM'de geçti; toplam tam 100.000.
- [~] QBE ve LLVM atomik sayaç ve eşzamanlı sağlayıcı testleri geçti. Reader ve exporter örnekleri tek sahipli kalıyor.
- [x] API, limit, cumulative temporality ve thread-safety durumları `docs/api.md`, `docs/metrics.md`, `docs/exporter-support.md` ve limitation kaydında belgelendi.

Çıkış kapısı:

- [x] Metrics matematiği ve histogram invariants property testleri QBE ve LLVM'de geçiyor.
- [x] Cardinality hiçbir kayıt yolunda sınırsız allocation yapmıyor; 100.000-label stress kapısı iki backend'de geçiyor.
- [x] Aynı atomik counter series için LLVM multi-worker sonucu tam 10.000; genel provider concurrent yolu ayrıca açık.

### `v0.3.0` — Faz 3: Prometheus MVP

Amaç: Deterministik ve standart uyumlu pull/scrape metrics çıktısı.

Bağımlılık: `v0.2.0`.

- [x] Prometheus text exposition `0.0.4` sabitlendi; OpenMetrics açıkça unsupported.
- [x] Pozitif output-byte bound alan, I/O yapmayan saf `render_metrics()` snapshot renderer iki backend'de geçti.
- [x] Metric/label adı normalization, label value ve HELP escaping; normalization collision'ında fail-closed davranış test edildi.
- [x] Pinned OTel `v1.62.0` unit politikası: known UCUM word table, `{annotation}` drop, `_per_` rates, unit-before-`_total`, idempotent suffix ve translation collision fail-closed iki backend'de geçti; değer/boundary/sum ölçeklenmiyor.
- [x] Histogram `_bucket`, `_sum`, `_count`, cumulative `le`, `+Inf` üretimi golden testte geçti.
- [x] Renderer bozuk bucket toplamını reddediyor; `+Inf == total count` iki backend'de doğrulandı.
- [x] Resource attribute promotion default kapalı; açıkça seçilen, 32-key hard-bound allowlist yalnız eşleşen güvenli alanları deterministik `target_info` olarak üretir, sensitive/collision config fail-closed; CI run #11 dört platformda geçti.
- [x] Stable deterministic text `0.0.4` output ve byte-for-byte golden fixture QBE/LLVM'de geçti.
- [x] Windows redirected `nox.terminal.write_raw` hatası `NOX-IO-001` olarak minimal fixture ve iki-backend audit ile kaydedildi; portable `print` containment CI run #12'de Windows LLVM/QBE dahil tüm matriste geçti.
- [x] Sağlayıcı kayıt sürerken tutarlı snapshot alabiliyor. Scrape renderer snapshot'ı kilit dışında işliyor.
- [x] Renderer yalnız snapshot/string modüllerine bağlı saf fonksiyon; render sırasında ağ I/O veya recursive telemetry yolu yok.
- [x] Saf HTTP scrape handler adapter'ı: yalnız `GET` + bounded configured path/4 KiB target, query-safe routing, 404/405/400/414/500 containment, correct content type ve no-store headers iki backend'de geçti; import/start side effect yok.
- [x] Gerçek fixture `nox.http.configure` ile body/header/read/connections/drain sınırları ve IPv4 loopback kullanıyor. Uygulama listener'ı ve erişim politikasını yönetiyor.
- [x] Dış Prometheus parser doğrulaması: checksum-verified `promtool` 3.16.0 golden fixture'ı kabul etti; OpenMetrics desteklenmiyor.
- [x] Gerçek NOX HTTP server/client scrape integration testi CI run #12'de dört platform × LLVM/QBE için 200/media-type/exact counter/Resource privacy/graceful shutdown ile geçti; Linux conformance işi iki response body'yi promtool ile kabul etti.
- [x] `examples/hello_metrics.nox` gerçek cumulative collection'ı allowlisted `target_info` ile text 0.0.4 çıktısına çeviriyor; QBE/LLVM script exact satırları doğruluyor.
- [x] Exporter support/security/API/Prometheus docs ve changelog güncellendi.

Çıkış kapısı:

- [x] Dış `promtool` 3.16.0 parser tüm mevcut text 0.0.4 golden çıktıları kabul ediyor.
- [x] Gerçek scrape adapter ve socket integration doğru family/value/media type üretiyor; checksum-verified promtool alınan response body'yi kabul ediyor.
- [x] 100.000 dinamik metric-label stress testi 1.000-series sınırında kalıyor; Resource promotion ayrıca 32-key allowlist hard-bound kullanıyor.

### `v0.4.0` — Faz 4: tracing core

Amaç: Deterministik parent-child ilişkili ve doğru lifecycle'a sahip span modeli.

Bağımlılık: `v0.1.0`; metrics yalnız diagnostics için opsiyonel.

- [x] `TracerProvider`, `Tracer`, `Span`, `SpanContext`, `TraceFlags` için tek sahipli kayıt yolu ve no-op uyumu.
- [x] `SpanKind`: INTERNAL, SERVER, CLIENT, PRODUCER, CONSUMER.
- [x] Sabit OTel sözleşmesine göre `Ok > Error > Unset` ve sadece Error için opsiyonel açıklama.
- [x] Span start/end wall timestamp ve monotonic nonnegative duration.
- [x] Recording ve no-op span ayrımı. Sampling kararları Faz 6'da.
- [x] Explicit parent `TelemetryContext` ve defensive span context.
- [x] `end()` idempotent ve `take_snapshot()` en fazla bir kez veri teslim ediyor.
- [x] End sonrası attribute yazımı snapshot'ı değiştirmiyor.
- [x] Clock anomaly deterministik davranışı.
- [x] Span, event ve link count/byte sınırları, ortak bütçe ve dropped count.
- [x] Event ve link attribute'ları kaydetme sırasında deep copy ve hassas anahtar filtresinden geçiyor.
- [x] Tip sınıflandırmalı exception event. Yalnız `exception.type` saklanıyor; mesaj, argüman veya stack kabul edilmiyor.
- [x] Resource ve scope ayrı kopyalarla snapshot'a bağlanıyor ve span bütçesine dahil.
- [x] Bellek içi trace exporter, span/byte sınırı ve bağımsız snapshot kopyaları.
- [x] Konsol trace exporter, alan allowlist'i, byte sınırı ve yeniden giriş koruması.
- [x] Early return, yakalanan hata, task await ve boş channel receive iptalinde `finally` cleanup testleri. `NOX-ASYNC-001` 2.2.70 ile doğrulandı.
- [x] Parent ended olsa da child aynı trace ID ile başlıyor.
- [x] `examples/hello_traces.nox` derlenen örneği.
- [x] İlk tracing dilimi [CI run #18](https://github.com/mburakmmm/pulse/actions/runs/45118374787) ile dört platformda QBE ve LLVM üzerinde doğrulandı.
- [x] Status, event ve link dilimi [CI run #19](https://github.com/mburakmmm/pulse/actions/runs/45119476289) ile dört platformda QBE ve LLVM üzerinde doğrulandı. Yeni NOX sınırlaması gözlemlenmedi.
- [x] Resource, güvenli exception ve async cleanup dilimi [CI run #20](https://github.com/mburakmmm/pulse/actions/runs/45131489631) ile dört platformda QBE ve LLVM üzerinde doğrulandı.
- [x] Yerel trace exporter'ları ve Faz 4 çıkış kapısı [CI run #21](https://github.com/mburakmmm/pulse/actions/runs/45132965158) ile dört platformda QBE ve LLVM üzerinde doğrulandı. `NOX-TYPE-003` kaydedildi.

Çıkış kapısı:

- [x] Hierarchy/lifecycle/double-end/clock testleri QBE ve LLVM'de geçiyor.
- [x] SDK `export_ended_span` yolu aynı span'ı ikinci kez dışa aktarmıyor. Elle verilen ayrık snapshot'lar çağıranın kontrolünde.
- [x] Default trace verisinde hassas alan filtresi ve konsol allowlist'i regresyon testleriyle doğrulandı.

### `v0.5.0` — Faz 5: W3C context propagation

Amaç: Güvenilmeyen taşıyıcılarda standart uyumlu, bounded ve açık context propagation.

Bağımlılık: `v0.4.0`.

- [x] `traceparent` için case-insensitive header adapter ve caller header spelling korunumu.
- [x] `traceparent` strict parser ve lowercase formatter.
- [x] Version, separator, length, hex, flags ve all-zero kontrolleri.
- [x] Yeni sürümlerde bilinen prefix okunuyor. Çıkış her zaman version 00.
- [x] Extract edilen context remote, sampled bit korunuyor.
- [x] Injection varsayılan olarak mevcut başlığı koruyor; aynı başlığın farklı case'leri çakışma sayılıyor.
- [x] İlk traceparent dilimi [CI run #23](https://github.com/mburakmmm/pulse/actions/runs/45762058875) ile dört platformda doğrulandı.
- [x] Bounded, ordered ve validated `tracestate`. Geçersiz state parent'ı düşürmez. İki başlık birlikte aktarılır.
- [x] `tracestate` [CI run #24](https://github.com/mburakmmm/pulse/actions/runs/46146922607) ile dört platformda QBE ve LLVM üzerinde doğrulandı. Dokuz iş başarılı.
- [x] Baggage parse/format, percent encode/decode ve duplicate policy. Codec sırayı korur, hedefe iletim ilk izinli değeri kullanır.
- [x] Baggage 64 üye ve 8192 bayt sınırı. Anahtar ve değerler ortak bayt bütçesine tabidir.
- [x] Trust boundary için varsayılan kapalı iletim ve hedefe özel anahtar allowlist'i. Üye properties iletilmez.
- [x] NUL karşılaştırması [NOX-STR-002](docs/nox-limitations.md#nox-str-002--string-equality-treats-nul-as-end-of-string) olarak kaydedildi. 2.2.70'te yeniden üretildi, yerel 2.2.107'de iki backend geçti.
- [x] Baggage [CI run #25](https://github.com/mburakmmm/pulse/actions/runs/46147965946) ile dört platformda QBE ve LLVM üzerinde doğrulandı. Dokuz iş başarılı.
- [x] Malformed/oversized headers için deterministik fuzz ve güvenlik testleri. Ham byte, kontrol karakteri ve whitespace ile gizlenen limit aşımları kapsanıyor.
- [x] Resmî W3C kaynaklarından uyarlanan fixture'lar ve parse/format round-trip property testleri CI test akışına bağlandı.
- [x] `elif` dalında optional narrowing sorunu [NOX-TYPE-004](docs/nox-limitations.md#nox-type-004--an-elif-guard-does-not-narrow-an-optional-argument) olarak kaydedildi. 2.2.70 ve 2.2.107 ile tekrarlandı.
- [x] İki eşzamanlı isteği açık span'larla bekleten bağlam izolasyonu testi.
- [x] İki ayrı NOX süreci arasında loopback HTTP ile inject/extract testi.
- Ertelenen isteğe bağlı özellik: TaskLocal kolaylığı için inheritance, restoration ve cancellation semantiği ayrıca doğrulanacak.
- [x] `examples/http_instrumentation.nox` explicit-context örneği.

Çıkış kapısı:

- [x] W3C fixture/fuzz/property testleri [CI run #26](https://github.com/mburakmmm/pulse/actions/runs/46173369982) ile dört platformda geçti. Yerel 2.2.107 denetimi de iki backend'de başarılı.
- [x] İki eşzamanlı isteğin trace ID, parent span ID, sampled biti ve vendor state'i ayrı kalıyor.
- [x] Baggage metrik etiketlerine ve izin verilmeyen taşıyıcıya sızmıyor.
- [x] Faz 5 kapanışı [CI run #28](https://github.com/mburakmmm/pulse/actions/runs/46465182665) ile doğrulandı. Dört platformda QBE ve LLVM başarılı.

### `v0.6.0` — Faz 6: sampling ve span processors

Amaç: Deterministik sampling ve bounded, truthful flush/shutdown pipeline.

Bağımlılık: `v0.4.0`, `v0.5.0`.

- [x] `DROP`, `RECORD_ONLY`, `RECORD_AND_SAMPLE` sözleşmesi ve kayıt/export ayrımı.
- [x] AlwaysOn ve AlwaysOff.
- [x] TraceIdRatioBased: `[0,1]`, SHA-256 ile deterministik trace-ID eşlemesi.
- [x] ParentBased: local/remote sampled kararları ve dört dal için override.
- [x] Non-recording span'ın geçerli propagation context'i.
- [x] Conditional expression ve optional protocol inference sınırları `NOX-TYPE-005` ve `NOX-TYPE-006` olarak kaydedildi.
- [x] Simple processor: pozitif exporter timeout bütçesi, monotonic süre kontrolü ve hassas metin içermeyen sonuçlar.
- [x] Kayıt ve bayt bütçeli FIFO batch kuyruğu. Aktif batch tamamlanana kadar bütçede kalıyor.
- [x] Kuyruk kapasitesi ve batch başına kayıt sınırı uygulanıyor.
- [x] Batch dolunca veya en eski kaydın scheduled delay süresi dolunca açık `poll()` ile gönderim.
- [x] Batch exporter’a timeout bütçesi iletiliyor ve geç tamamlanan işlem timeout olarak işaretleniyor.
- [x] Batch shutdown timeout. Kalan süre export’a aktarılıyor, gönderilemeyen kayıtlar sayılarak bırakılıyor.
- [x] `drop_newest` politikası ve ayrı doluluk/geçersiz kayıt sayaçları.
- [x] Caller-driven kayıt yolunda bounded enqueue. Export yalnız açık poll/flush/shutdown ile başlıyor.
- [x] Worker exporter beklerken başka bir kayıt kabul ediliyor. Export kuyruk kilidi dışında çalışıyor.
- [x] Force-flush bariyeri çağrıdan önce kabul edilen FIFO önekini kapsıyor. Sonraki kayıtlar kuyrukta kalıyor.
- [x] Caller-driven shutdown yeni kayıtları reddediyor, kalanları deadline içinde gönderiyor veya sayarak bırakıyor.
- [x] Worker tabanlı shutdown: admission kapanışı, timeout, join ve paylaşılan kaynakların join sonrasında bırakılması.
- [x] Boş flush ve tekrar shutdown belgelenmiş sonuçlar üretiyor.
- [x] Flush ve shutdown [CI run #34](https://github.com/mburakmmm/pulse/actions/runs/46928289296) ile dört platformda QBE ve LLVM üzerinde doğrulandı.
- [x] Çağıran kontrollü senkron batch poll yolu QBE ve LLVM’de çalışıyor.
- [x] Batch retry: geçici/kalıcı/kısmi sonuç ayrımı, exponential backoff ve ±%20 jitter, deneme ve elapsed sınırları.
- [x] Worker testinde yavaş exporter, kapasite aşımı ve eşzamanlı shutdown.
- [x] Worker flush bariyeri aktif batch ve bekleyen FIFO önekini kapsıyor. Eşzamanlı kabul edilen sonraki kayıtlar kuyrukta kalıyor.
- [x] Worker flush [CI run #37](https://github.com/mburakmmm/pulse/actions/runs/47046061967) ile dört platformda QBE ve LLVM üzerinde doğrulandı.
- [x] Worker iptali ve kaynaklar bırakıldıktan sonra kayıt girişiminin reddedilmesi.
- [x] Worker yaşam döngüsü [CI run #35](https://github.com/mburakmmm/pulse/actions/runs/47044929644) ile dört platformda QBE ve LLVM üzerinde doğrulandı.
- [x] Batch diagnostic snapshot retry, terminal hata, kısmi ret ve queue drop sayacı sunuyor. Okuma export başlatmıyor.

Çıkış kapısı:

- [x] Sampling 0%, 100% ve parent-based senaryoları [CI run #30](https://github.com/mburakmmm/pulse/actions/runs/46489194183) ile dört platformda QBE ve LLVM üzerinde geçti.
- [x] Bekleyen ve başarısız exporter testlerinde kayıt kabulü bounded, aktif batch kuyruk bütçesine dahil.
- [x] Shutdown sonrasında worker join ve kaynak bırakma, iptal ve tekrarlanan çağrılar [CI #38](https://github.com/mburakmmm/pulse/actions/runs/47050978848) ile doğrulandı.

### `v0.7.0` — Faz 7: OTLP model, mapping ve protobuf

Amaç: Resmî schema'ya göre gerçek OTLP protobuf bytes üretmek.

Bağımlılık: `v0.2.0`, `v0.4.0`, sabitlenmiş standards matrix.

- [x] OTLP v1.11.1 trace ve metrics şemaları, bağımlılıkları ve SHA-256 manifesti eklendi.
- [x] Ortak bounded protobuf yazıcı ve trace eşlemesi sabitlenmiş `nox.protobuf.Writer` ile çalışıyor.
- [x] Trace wire types, alan numaraları, nested messages ve enum değerleri bağımsız `protoc` ile doğrulandı.
- [x] Pulse attribute modeli için `AnyValue` scalar ve array eşlemesi, tam signed int64 dahil.
- [x] Immutable `AttributeValue.Bytes` değerleri `AnyValue.bytes_value` olarak yazılıyor. Boş bayt dizisi, NUL ve yüksek baytlar bağımsız fixture’larla doğrulandı. [CI #46 OTLP doğrulaması](https://github.com/mburakmmm/pulse/actions/runs/47165374652/job/144463893920)
- [x] Trace/span/parent ID’leri protobuf’da ham bayt olarak yazılıyor.
- [x] ResourceSpans/ScopeSpans/Span eşlemesi.
- [x] Span events, links, status, flags, dropped counts ve timestamps.
- [x] ResourceMetrics/ScopeMetrics/Metric/data-point eşlemesi ve scope schema URL aktarımı.
- [x] Counter, UpDownCounter, Histogram ve cumulative temporality.
- [x] Trace encoder mevcut `Clock.wall_time_ns()` değerini tam tamsayı olarak taşıyor. Zaman çözünürlüğü kaynak saate bağlı.
- [x] `OtlpRequestEncoder` desteklenmeyen sinyal ve kodlamaları, geçersiz byte bütçesini ve yanlış sinyal kullanımını reddediyor.
- [x] `protoc 36.2` ile üretilen trace ve metrics golden fixture’ları bağımsız CI kapısına bağlandı.
- [x] Pulse trace çıktısı QBE ve LLVM’de bağımsız protobuf decoder ve golden byte karşılaştırmasından geçiyor. [CI #43 OTLP doğrulaması](https://github.com/mburakmmm/pulse/actions/runs/47137302423/job/144363141160)
- [x] Trace testleri geçersiz UTF-8, geçersiz ID, ters timestamp ve yük boyutu sınırını kapsıyor.
- [x] Pulse metrics çıktısı için bağımsız decoder, malformed/oversized payload ve tam sayı testleri. [CI #45 OTLP doğrulaması](https://github.com/mburakmmm/pulse/actions/runs/47162520420/job/144453635460)
- [x] OTLP JSON kodlaması `unsupported` olarak belgelendi. [Exporter desteği](docs/exporter-support.md)

Çıkış kapısı:

- [x] Bağımsız decoder Pulse trace ve metrik çıktılarını golden fixture’larla eşleştiriyor.
- [x] Trace ve metrik fixture’ları 64 bit tamsayı, timestamp ve ham ID değerlerinin korunduğunu doğruluyor.
- [x] Fixture’lar pinned şemadan temiz checkout’ta yeniden üretilip okunuyor. [CI #41 OTLP doğrulaması](https://github.com/mburakmmm/pulse/actions/runs/47132250232/job/144344897661)
- [x] Faz 7 kapanışında dört platformda QBE ve LLVM ile çekirdek testleri ve bağımsız OTLP kapısı geçti. [CI #46](https://github.com/mburakmmm/pulse/actions/runs/47165374652)

### `v0.8.0` — Faz 8: OTLP/HTTP exporters

Amaç: Traces ve metrics'i gerçek Collector'a güvenli ve bounded HTTP üzerinden göndermek.

Bağımlılık: `v0.6.0`, `v0.7.0`.

- [x] Transport abstraction ve injected fake transport.
- [x] Base endpoint ile signal-specific endpoint precedence.
- [x] `/v1/traces` ve `/v1/metrics` routing.
- [x] `application/x-protobuf` gövdeleri iki sinyalde gerçek loopback aktarımında bayt bayt doğrulandı. [CI #47](https://github.com/mburakmmm/pulse/actions/runs/47310635284)
- [x] Açık HTTPS başlık yapılandırması, isim/değer sınırları ve gizli değer içermeyen hata sonuçları. [CI #49](https://github.com/mburakmmm/pulse/actions/runs/47363794887)
- [x] HTTPS varsayılan. Güvenilmeyen TLS sertifikası testte reddedildi. HTTP açık yapılandırma gerektiriyor.
- [x] İstek ve yanıt limitleri, per-request zaman bütçesi, span batch sınırı ve metrik nokta sınırı doğrulandı. [Akış CI #48](https://github.com/mburakmmm/pulse/actions/runs/47312732750)
- [x] Success, timeout, invalid response ve redirect sonuçları taşıma katmanında sınıflandırılıyor.
- [x] HTTP 429/502/503/504 retryable. Diğer HTTP hata durumları, yanlış medya türü ve redirect kalıcı hata.
- [x] Trace batch processor, OTLP exporter’da sınırlı exponential backoff, jitter, deneme ve elapsed bütçesini uyguluyor.
- [x] `Retry-After` saniye ve HTTP tarih biçimlerini işliyor. Süre bütçeye sığmıyorsa retry başlamıyor. [CI #50](https://github.com/mburakmmm/pulse/actions/runs/47366395581)
- [x] Protobuf partial success reddedilen kayıt sayısına çevriliyor ve yeniden denenebilir sayılmıyor.
- [x] Exporter HTTP çağrısı doğrudan NOX taşımasına gidiyor ve framework instrumentation hook’u çağırmıyor.
- [x] İsteğe bağlı gzip, iki sinyal ve iki backend için bağımsız gzip açma testi ve gerçek Collector 0.166.0 ile doğrulandı. [CI #56 Collector işi](https://github.com/mburakmmm/pulse/actions/runs/47524908992/job/145689179396)
- [x] Endpoint güven sınırı ve DNS politikası belgelendi. Haricen seçilen hedefler için tam IP-literal URL izin listesi ve istemci hedef bağı uygulanıyor. [CI #55](https://github.com/mburakmmm/pulse/actions/runs/47523709253)
- [x] Sabit OpenTelemetry Collector 0.166.0, QBE ve LLVM trace gönderilerini aldı.
- [x] Sabit Collector 0.166.0, QBE ve LLVM kümülatif metrik gönderilerini aldı.
- [x] Loopback HTTP rejection, retry, timeout ve partial success testleri ile gerçek Collector toparlanması doğrulandı.
- [x] Collector’ın dosya çıktısında izinli öznitelik korundu. Test kimlik bilgisi ve HTTP gövdesi kayda ulaşmadı.
- [x] `examples/otlp_collector.nox` iki backend’de derlendi ve gerçek Collector’a gönderim yaptı.

Çıkış kapısı:

- [x] Collector’ın dosya çıktısında iki sinyalin alanları doğrulandı. [CI #51 Collector işi](https://github.com/mburakmmm/pulse/actions/runs/47521039798/job/145677235100)
- [x] Gerçek Collector endpoint’i en az 60 saniye erişilemez kaldı. LLVM ve QBE kuyruk, retry, flush, shutdown ve toparlanma kapılarını geçti. [CI #53 Collector işi](https://github.com/mburakmmm/pulse/actions/runs/47522550651/job/145681912034)
- [x] Gerçek HTTP akışındaki partial rejection, ret sayısıyla dönüyor ve tam başarı sayılmıyor.

### `v0.9.0` — Faz 9: gelişmiş metrics

Amaç: Views, bağımsız readers ve doğru delta temporality.

Bağımlılık: `v0.2.0`, `v0.8.0`.

- [x] Enstrüman adı, `*` ve tam kapsam adı seçicili view’lar.
- [x] Drop aggregation, öznitelik izin listesi ve özel histogram sınırları.
- [x] Geçersiz ve çakışan view’lar sağlayıcı kurulurken reddediliyor. Prometheus ve OTLP’nin dışa aktarma adı çakışma politikaları belgelendi.
- [x] View’lar enstrüman kaydında çözülüyor. İzin listesi kardinalite hesabından önce uygulanıyor. QBE ve LLVM testleri Prometheus çıktısını ve eşzamanlı kayıt altında özel kovaları doğruladı. [CI #57](https://github.com/mburakmmm/pulse/actions/runs/47549590915) · [Protobuf ve uyumluluk kanıtı](docs/compatibility.md#metric-views)
- [x] SDK tanı sayaçları sağlayıcıya özgü `diagnostics_snapshot()` üzerinden okunuyor. Kullanıcı metrik koleksiyonuna tanı serisi eklenmiyor. QBE ve LLVM’de taşma işareti, gizlilik ve başarısız exporter testi geçti. [CI #58](https://github.com/mburakmmm/pulse/actions/runs/47566126892)
- [x] Her kümülatif okuyucu son başarılı snapshot zamanını bağımsız tutuyor. Okuyucular aynı sağlayıcı başlangıcını ve ölçüm toplamlarını kullanıyor. [CI #59](https://github.com/mburakmmm/pulse/actions/runs/47567048475)
- [x] Her delta okuyucusu kendi kontrol noktasını tutuyor. Counter, UpDownCounter ve histogram için iki backend doğrulandı. [CI #60](https://github.com/mburakmmm/pulse/actions/runs/47668117394)
- [x] Başarısız dışa aktarımda aynı aralık tekrar sunuluyor. OTLP kısmi başarıda kabul edilen noktalar tekrar gönderilmiyor.
- [x] Delta okuyucusu yalnızca tamamlanan aralığı kontrol noktası olarak kaydediyor. Sağlayıcının kümülatif değerleri korunuyor.
- [x] Kümülatif restart semantiği doğrulandı. Yeni sağlayıcı kendi başlangıcı ve yeni sayaç toplamıyla başlıyor.
- [x] Kümülatif Prometheus ve OTLP okumaları aynı toplamları bağımsız toplama zamanlarıyla görüyor.
- [x] ObservableGauge tek sahipli sağlayıcıda bir tamsayı noktası ve işbirlikçi callback süresiyle çalışıyor. LLVM ve QBE’de ayrı okuyucular, iptal, kapanış, gizlilik ve geç örnekler doğrulandı. [CI #62](https://github.com/mburakmmm/pulse/actions/runs/47670284983)
- [x] ObservableCounter ve ObservableUpDownCounter kaynak başlangıç zamanıyla tek sahipli sağlayıcıda çalışıyor. LLVM ve QBE’de kümülatif ve delta sonuçları, zamanında ve geç fark edilen sıfırlamalar ve gizlilik doğrulandı. [CI #65](https://github.com/mburakmmm/pulse/actions/runs/48777628784)
- [ ] Exemplars yalnız gerçek sampled context, bounded reservoir ve privacy policy ile.
  - [ ] İlk dilimde opt-in histogram kaydı için açık `TelemetryContext`
        ve ölçüm anındaki gerçek zamanı kullan. Her seri ve kovada en fazla
        bir gözlem sakla. Filtrelenmiş öznitelikleri yalnız açık izinle ekle.
  - [ ] Örnekleri ilgili kümülatif veya delta zaman aralığında doğrula.
        İki okuyucu ve başarısız dışa aktarım testleriyle bağımsızlığı koru.
        [Sabit OpenTelemetry SDK sözleşmesi](https://github.com/open-telemetry/opentelemetry-specification/blob/18c5c1706e346fec3bdb5e135a6e3a78f461e586/specification/metrics/sdk.md#exemplar)
- [ ] Uygulanmayan advanced feature'ları açıkça `unsupported` işaretle.

Çıkış kapısı:

- [x] İki delta okuyucusu ve bir kümülatif okuyucu aynı ölçümleri birbirini etkilemeden okuyor.
- [x] Başarısız delta dışa aktarımından sonra aynı zaman aralığı ve değerler yeniden sunuluyor.
- [ ] Opsiyonel observable/exemplar özelliklerinin lifecycle/privacy testleri var veya dürüstçe ertelenmiş.

### `v0.10.0` — Faz 10: Obsidian correlation bridge

Amaç: Logging ownership'ını bozmadan küçük, immutable trace correlation snapshot'ı.

Bağımlılık: `v0.4.0`, `v0.5.0`.

- [ ] Neutral bridge contract: trace_id, span_id, trace_flags, opsiyonel request ID.
- [ ] Baggage veya tüm span attributes bridge'den geçmiyor.
- [ ] Obsidian bağımlılığı core'a girmiyor; circular import testi.
- [ ] Pulse absent/disabled iken Obsidian aynı biçimde çalışıyor.
- [ ] Ended/non-recording span snapshot davranışı.
- [ ] Mismatched adapter version hatası güvenli ve actionable.
- [ ] Double logging ve exporter/log recursion testleri.
- [ ] Feather SQL span içi log correlation acceptance testi; bind values yok.
- [ ] `examples/obsidian_correlation.nox` derlenen örneği.
- [ ] Ownership ADR ve version compatibility belgesi.

Çıkış kapısı:

- [ ] Tek trace boyunca loglarda doğru trace/span ID var.
- [ ] Disabled/absent Pulse hiçbir log kaybına veya crash'e yol açmıyor.
- [ ] Dependency graph döngüsüz.

### `v0.11.0` — Faz 11: ekosistem adapter'ları

Amaç: Core'u kirletmeden gerçek NOX framework akışlarında instrumentation.

Bağımlılık: İlgili framework sürümleri ayrıca pinlenecek.

#### Aether / Nyx

- [ ] Inbound W3C extract ve SERVER span.
- [ ] Low-cardinality route-template naming; raw URL/user ID yok.
- [ ] Pinned semantic-convention HTTP attributes.
- [ ] Success/error/cancel/timeout boyunca guaranteed end.
- [ ] Request count, duration ve active request metrics doğruluğu.

#### Nova

- [ ] CLIENT span ve trace headers inject.
- [ ] Authorization/Cookie ve user header overwrite güvenliği.
- [ ] Pulse OTLP endpoint recursion exclusion.
- [ ] Transport error ile HTTP status ayrımı.
- [ ] Retry boyunca doğru parentage ve duplicate span politikası.

#### Feather / Atlas

- [ ] CLIENT DB span ve low-cardinality operation.
- [ ] Raw SQL bind, credential, DSN ve result row capture yok.
- [ ] Pool/query duration metrics ve label-cardinality sınırı.

#### Quartz ve diğerleri

- [ ] Deterministic clock/ID/in-memory exporter assertion helpers.
- [ ] Quartz runtime dependency değil.
- [ ] Chronos/Rune/Aura ihtiyaçları ayrı privacy/capability değerlendirmesiyle opt-in.
- [ ] Mobile/WASM desteği kanıt olmadan ilan edilmiyor.

#### Entegrasyon kapısı

- [ ] Aether → Nyx → Feather/Atlas → Nova multi-hop trace testi.
- [ ] Trace ID korunuyor, her hop yeni doğru child span ID alıyor.
- [ ] Metrics doğru ve low-cardinality.
- [ ] Varsayılan payload/log/span içinde credentials, bodies, email, SQL params yok.

### `v0.12.0` — Faz 12: reliability, security ve performance

Amaç: Üretim adayının sınırlarını ölçmek ve hata altında güvenilirliğini kanıtlamak.

Bağımlılık: Önceki bütün zorunlu fazlar.

- [ ] Threat-model suite: malicious headers, baggage, labels, redirects, TLS, UTF-8, retry storms.
- [ ] Queue/payload/attribute/event/link/cardinality toplam memory-budget hesabı.
- [ ] Repeated startup/shutdown ve worker leak torture.
- [ ] Slow exporter + fast producer stress.
- [ ] Flush during recording ve shutdown during export stress.
- [ ] Same-span double-end race.
- [ ] Provider reconfiguration quiescence veya safe rejection.
- [ ] Diagnostics recursion ve self-observability isolation.
- [ ] Fuzz: W3C, baggage, protobuf decoder varsa, Prometheus escaping, config/env.
- [ ] Property tests: histogram count, counter monotonicity, accepted-record terminal states.
- [ ] `counter.add()` one/many-series benchmark.
- [ ] Histogram record benchmark.
- [ ] Span sampling on/off benchmark.
- [ ] Propagation parse/inject benchmark.
- [ ] Export throughput ve p50/p95/p99 hot-path latency.
- [ ] Peak heap at configured limits.
- [ ] CPU under exporter outage.
- [ ] Drop/loss counts under overload.
- [ ] Flush/shutdown completion measurements.
- [ ] Her ölçümde backend, OS, CPU, compiler SHA, warmup, sample count.
- [ ] Tasarım bütçeleri ile ölçülmüş sonuçları ayır; uydurma sayı yok.
- [ ] `docs/performance.md` ve security review güncellemesi.

Çıkış kapısı:

- [ ] Tekrarlı stress koşularında leak/deadlock/use-after-free belirtisi yok.
- [ ] Kaynak sınırları ölçülmüş ve belgelenmiş.
- [ ] P0/P1 security veya correctness açığı yok.

### `v0.13.0` — Faz 13: release candidate

Amaç: Destek iddialarını dondurmak ve platformlar arası yayın kanıtını tamamlamak.

Bağımlılık: Tüm zorunlu fazlar.

- [ ] Kamu API freeze proposal ve compatibility review.
- [ ] `README.md` desteklenen/unsupported feature tablosu.
- [ ] `docs/api.md`, architecture, compatibility, standards, exporter support final audit.
- [ ] Feature-to-test matrix eksiksiz.
- [ ] Migration ve upgrade belgeleri.
- [ ] `CHANGELOG.md`: Added/Changed/Fixed/Removed/Security.
- [ ] Lisans ve üçüncü taraf notices/dependency audit.
- [ ] Lockfile tekrar üretilebilirlik testi.
- [ ] Tüm örnekler compile ve execute.
- [ ] Package artifact install/import smoke.
- [ ] QBE full deterministic behavior suite.
- [ ] LLVM full suite ve ayrı real multi-worker job.
- [ ] Linux x64, Linux ARM64, macOS ARM64, Windows x64 destek matrisi.
- [ ] Collector ve Prometheus conformance job'ları.
- [ ] Security/privacy regression suite.
- [ ] Release artefakt checksum/SBOM/signing politikası.
- [ ] Registry submission ile gerçek registry availability ayrımı.
- [ ] Release rollback değil forward-fix prosedürü.

Çıkış kapısı:

- [ ] İlan edilen her özellik behavioral test ve belgeye bağlı.
- [ ] CI yeşil; skip/unsupported doğru ve gerekçeli.
- [ ] P0/P1 defect yok; bilinen limitler release notes'ta.
- [ ] Tag ve release aday artefaktı immutable süreçle üretilebiliyor.

### `v1.0.0` — stabil sürüm

- [ ] `v0.13.0` sahada belirlenen gözlem süresini kritik hata olmadan tamamladı.
- [ ] Stabil API listesi ve semver garantisi onaylandı.
- [ ] Supported NOX compiler aralığı ve tam test SHA'sı yayınlandı.
- [ ] Supported platform/backend/exporter/encoding/temporality matrisi yayınlandı.
- [ ] AGENTS kabul senaryoları A–O'nun tümü kanıtlandı veya kapsam dışı olanlar iddiadan çıkarıldı.
- [ ] Final security, privacy, interoperability ve release review tamamlandı.
- [ ] `v1.0.0` tag/release yalnız bütün kapılar yeşilken üretildi.

## 6. Her değişiklikte yinelenen kontrol listesi

Bu liste her PR/commit için uygulanır:

- [ ] İlgili faz, dosyalar ve başarı ölçütü çalışma başında belirtildi.
- [ ] Bilinmeyen NOX sözdizimi/API için minimal compiling spike yapıldı.
- [ ] Type/ownership/lifecycle tasarımı implementasyondan önce yazıldı.
- [ ] En küçük vertical slice: API → core → memory test → failure path → integration.
- [ ] Targeted tests hemen çalıştırıldı.
- [ ] Full suite ve iki backend sonucu kaydedildi.
- [ ] Protokol iddiası internal round-trip dışında bağımsız kanıtlandı.
- [ ] Yeni attribute/header/payload/diagnostic privacy açısından incelendi.
- [ ] Queue/cardinality/attribute/batch/retry/shutdown sınırları incelendi.
- [ ] Kamu API veya davranış değişikliği docs/changelog'a işlendi.
- [ ] Failing test zayıflatılmadı; blocker açıkça raporlandı.

## 7. Kabul senaryoları izleme matrisi

| Kimlik | Senaryo | İlk hedef sürüm | Durum |
|---|---|---:|---|
| A | 10 × 1.000 exact counter | `v0.2.0` | `[~] atomik tek-series QBE + LLVM geçti; provider/export bağlantısı açık` |
| B | Histogram boundary ve Prometheus/OTLP uyumu | `v0.8.0` | `[ ]` |
| C | 100.000 label altında 1.000-series bound | `v0.2.0` | `[x] QBE + LLVM` |
| D | Aether→Nova distributed trace | `v0.11.0` | `[ ]` |
| E | Obsidian SQL span correlation, bind yok | `v0.10.0` | `[ ]` |
| F | 0/100/parent sampling | `v0.6.0` | `[ ]` |
| G | 60 sn exporter outage bounded | `v0.8.0` | `[ ]` |
| H | Truthful flush ve safe shutdown | `v0.6.0` | `[ ]` |
| I | Independent OTLP decode + Collector | `v0.8.0` | `[x]` LLVM ve QBE Collector 0.166.0 karşılaştırması |
| J | QBE/LLVM deterministic parity | `v0.13.0` | `[ ]` |
| K | Default privacy yasaklı değerler yok | Her sürüm | `[x] v0.1.0; her sürüm yeniden koşar` |
| L | Disabled mode side-effect free | `v0.1.0` | `[x]` |
| M | Malformed baggage bounded/safe | `v0.5.0` | `[x]` |
| N | Partial OTLP success truthful | `v0.8.0` | `[ ]` |
| O | Resource/scope fidelity round-trip | `v0.7.0` | `[x]` Trace ve metrik fixture’larında Resource değeri, scope kimliği ve schema URL korundu. |

## 8. Bilinçli olarak ertelenen/kapsam dışı işler

- `[-]` OTLP/gRPC initial release için ertelendi: NOX transport artık mevcut, ancak gerçek Collector conformance ve connection/deadline lifecycle testleri olmadan destek ilan edilmeyecek.
- `[-]` Full OTLP logs pipeline: Obsidian sahiplik ADR'si olan ayrı bir gelecek sürüm konusu.
- `[-]` File exporter: path traversal/symlink/permissions/size politikasıyla ayrı sürüm önerisi.
- `[-]` OpenMetrics: Prometheus text MVP'sinden sonra, pinned parser ve fixture ile değerlendirilecek.
- `[-]` Automatic universal task context: gerçek TaskLocal/spawn/thread kanıtı yoksa eklenmeyecek.
- `[-]` Automatic monkey-patching: kapsam dışı.
- `[-]` APM SaaS, Collector, storage/query UI, alerting ve billing: kapsam dışı.
- `[-]` Request/response bodies, raw SQL values, credentials, PII/health data default capture: yasak.
- `[-]` NOX compiler/stdlib değişikliği: ayrı upstream proposal ve review olmadan yapılmayacak.

## 9. Risk kaydı

| Risk | Etki | Azaltma / karar kapısı | Durum |
|---|---|---|---|
| NOX API'leri plan metninden farklı olabilir | Compile/runtime hatası | 2.2.126 exact build-info pin + compiling smoke | Azaltıldı / upgrade başına audit |
| Formatter regresyonu generic veya binary kaynak semantiğini bozabilir | Kamu API kaynakları bozulur | check→fmt→check capability fixtures | Kapatıldı / regresyon kapısı aktif |
| Pass-only class formatter gövdeyi siliyordu (`NOX-FMT-004`) | Format sonrası geçersiz kaynak | Pozitif check → format → check regresyonu | 2.2.38'de kapalı |
| Optional float class state codegen olmuyordu (`NOX-CODEGEN-001`) | Histogram empty min/max temsili build'i durdurur | Pozitif QBE ve LLVM build regresyonu | 2.2.38'de kapalı |
| Redirected `nox.terminal.write_raw` Windows'ta hata veriyor (`NOX-IO-001`) | Golden/CLI helper redirected stdout altında düşer | Minimal platform/backend probe + portable `print` helper; CI run #12 Windows LLVM/QBE containment geçti | Açık / contained |
| Typed enum/match regress edebilir | `AttributeValue` exhaustiveness bozulur | ADR-0006 + iki-backend smoke | Kapatıldı / regresyon kapısı aktif |
| `str` protobuf binary fidelity bozulabilir | OTLP bozulur | NUL/high-byte, byte bridge, protobuf ve Collector round-trip kapıları | Azaltıldı |
| Task-local miras yok ve backend transferleri farklı | Context leakage | Explicit immutable context temel API | Tasarım limiti |
| QBE background worker desteklemez | Batch semantiği farklı | ADR-0002 cooperative/sync fallback; processor testleri Faz 6'da | Karar verildi / uygulama açık |
| NaN karşılaştırma regresyonu | Geçersiz metric/span değeri kaçabilir | QBE/LLVM parity gate + Faz 1 finite validator | Kapatıldı / regresyon kapısı aktif |
| Clock çözünürlüğü hedefe göre değişir | Sahte precision riski | `now_ns`/`monotonic_ns` + hedef çözünürlük disclosure | Tasarım limiti |
| Module globals worker-local olabilir | Metrics kaybı/race | Ownership/atomics/channel audit ve real LLVM test | Açık |
| Şema derleyici yok; field numaraları elle eşlenir | Wire-format hata riski | Public wire codec + pinned schema + independent fixtures/decoder | Faz 7 açık |
| HTTP/TLS ayrıntıları eksik olabilir | Exporter hataları | Binary/header/redirect/timeout/self-signed rejection geçti; trusted-chain/hostname matrisi açık | Azaltıldı |
| HTTP method/body validasyonu regress edebilir | Yanlış request config veri kaybeder | İki-backend loopback regression | Kapatıldı / kapı aktif |
| NOX HTTP server varsayılan olarak wildcard bind kullanıyor (`NOX-HTTP-004`) | İstenmeden tüm arayüzlere metrics açılabilir | 2.2.38 ile explicit bind. Fixture IPv4 loopback kullanıyor. | Bind API açığı kapalı |
| Cardinality/queue kopyaları gizli bellek büyütür | OOM | Allocation-before-limit yasağı ve total memory budget | Açık |
| Adapter dependency cycle | Core taşınabilirliği bozulur | Leaf packages + import graph CI | Açık |

## 10. Sürüm kanıt kaydı şablonu

Her sürüm kapanışında aşağıdaki kayıt kopyalanıp doldurulur:

```text
Sürüm / faz:
Durum ve tarih:
Dosyalar:
NOX sürümü ve tam SHA:
Platform / CPU:
Kamu API değişiklikleri:
Standart/spec/schema sürümleri:
Çalıştırılan kesin komutlar:
QBE sonucu (test sayısı / fail / skip):
LLVM sonucu (test sayısı / fail / skip):
Collector/Prometheus conformance:
Concurrency/security sonuçları:
Ölçülen kaynak/performance sonuçları:
Bilinen sınırlamalar:
Ertelenen maddeler:
Changelog/release etkisi:
Commit/tag:
```

## 11. Kanıt günlüğü

### `v0.0.1` / Faz 0

- Durum ve tarih: yerel kapı 2026-11-11'de, dört hedefli uzak core kapısı 2026-11-14'te geçti.
- NOX: daha sonra doğrulanıp baseline yapılan `2.1.64`, `be3458c332c8234baa8f3f8ac2ae9601db24321e`.
- Platform: macOS ARM64 yerel; CI run #7'de macOS ARM64, Linux x64, Linux ARM64 ve Windows x64 portable core geçti. Unix capability auditleri üç Unix hedefinde geçti.
- Kalanlar: system-trusted/hostname TLS matrisi ve sonraki fazların conformance kapıları.
- Commit/tag: `8a81f3d272a3f5eae0937b0f7e0477ca178d7586`; tag yok.

### `v0.1.0` / Faz 1

- Durum ve tarih: ortak telemetry primitives yerel kapısı geçti, 2026-11-12.
- Dosyalar: `api/`, `core/`, `sdk/`, Phase 1 unit/property/security/golden testleri ve ilgili belgeler.
- NOX: izole resmî `noxc 2.1.64`, `be3458c332c8234baa8f3f8ac2ae9601db24321e`; sistem derleyicisi bu fazda kullanılmadı veya değiştirilmedi.
- Platform: macOS ARM64.
- Kamu API: explicit context, metrics/tracing base contracts, no-op providers; recording SDK veya exporter iddiası yok.
- Kesin kapılar: `NOXC=<isolated-2.1.64> bash scripts/run-phase1-tests.sh llvm` ve aynı komut `qbe`.
- QBE: 12 modül type-check; 3 unit dosyası, 1 security, 1 seeded property ve 1 golden fixture geçti; fail/skip yok.
- LLVM: aynı sonuç; fail/skip yok.
- Security/resources: record-boundary sensitive drop, defensive copy, finite değer, count/byte/cardinality/queue/deadline config sınırları geçti.
- Collector/Prometheus/concurrency/performance: bu fazın kapsamı değil; ilgili sonraki fazlarda açık.
- Bilinen sınırlamalar: `NOX-FMT-004`, explicit context ve QBE cooperative tasarım sınırları devam ediyor.
- Changelog/manifest: güncellendi; manifest `0.1.0`.
- Commit/tag: henüz yok; bu kayıt yayın iddiası değildir.

### `v0.2.0` / Faz 2

- Durum ve tarih: yerel kapı ve dört hedefli uzak core kapısı 2026-11-14'te geçti; manifest `0.2.0`.
- Dosyalar: `metrics/`, metric API/model/reader, memory/console exporter'ları, unit/property/security/concurrency/stress testleri ve ilgili belgeler.
- NOX: izole resmî `noxc 2.1.64`, `be3458c332c8234baa8f3f8ac2ae9601db24321e`; sistem derleyicisi bu fazda kullanılmadı veya değiştirilmedi.
- Kamu API: Counter, UpDownCounter ve explicit Histogram için bounded cumulative single-owner recording provider; cumulative reader ve bounded memory/console exporter'ları.
- Kesin yerel kapılar: `NOXC=<isolated-2.1.64> bash scripts/run-phase2-tests.sh llvm`, aynı komut `qbe` ve `bash scripts/run-ci-core.sh`.
- QBE/LLVM: 10 metrics unit dosyası, aggregation property, privacy, 100.000-label stress ve 10 worker × 1.000 atomic counter kapıları geçti; fail/skip yok.
- Stress sonucu: 100.000 benzersiz set, 1.000 point hard sınırı, toplam 100.000; ölçüm drop/double-count yok.
- Uzak platform: CI run #8, commit `190d154041bf8c317471bb52404ff46426761af1`; macOS ARM64, Linux x64, Linux ARM64 ve Windows x64 portable core tamamen yeşil.
- Security/concurrency: record-boundary sensitive drop geçti; aynı atomik seri tam 10.000. General provider, registry, histogram, reader ve exporter thread-safe değildir.
- Collector/Prometheus conformance: Faz 2 kapsamı değil; Prometheus Faz 3'te, OTLP sonraki fazlarda açık.
- Bilinen NOX sınırlamaları: `NOX-CODEGEN-001` ve `NOX-CODEGEN-002`; iki backend expected-failure/containment kapıları kalıcı.
- Changelog/release etkisi: manifest/build identity `0.2.0`; tag veya release artefaktı henüz yok.
- Commit/tag: uygulama commit'i `190d154041bf8c317471bb52404ff46426761af1`; tag yok.

### `v0.3.0` / Faz 3 — aktif, yayın kapanışı değil

- Durum ve tarih: renderer, allowlisted `target_info`, gerçek scrape ve pinned unit translation kapıları 2026-11-20'de geçti; general concurrent collection açık olduğu için sürüm tamamlanmadı.
- NOX: izole resmî `noxc 2.1.64`, `be3458c332c8234baa8f3f8ac2ae9601db24321e`; sistem derleyicisi bu fazda kullanılmadı veya değiştirilmedi.
- Kamu API: bounded text 0.0.4 renderer, default-off 32-key Resource allowlist ve saf `HttpRequest` → `HttpResponse` scrape adapter'ı; Pulse listener başlatmıyor.
- Yerel kapılar: `scripts/run-ci-core.sh`, `scripts/run-phase3-tests.sh llvm|qbe`, `scripts/run-prometheus-conformance.sh` ve `scripts/run-prometheus-scrape-integration.sh llvm|qbe` geçti.
- Uzak platform: CI run #13, commit `8d01f51e6d1a6adb816c0e8cf5c24ac4830f17ec`; macOS ARM64, Linux x64, Linux ARM64 ve Windows x64 core suite gerçek scrape ve unit translation dahil QBE + LLVM geçti; üç capability işi ve final required-gates işi yeşil.
- Conformance: checksum-verified promtool 3.16.0 golden fixture'ı ve gerçek LLVM/QBE HTTP response body'lerini kabul etti.
- Security/resources: output/path/target/Resource allowlist hard bound; non-GET/body/oversized target containment; sensitive Resource sentinel yok; 100.000 label → 1.000 series sınırı devam ediyor.
- Bilinen NOX sınırlamaları: `NOX-IO-001` expected-failure audit ile contained; `NOX-HTTP-004` nedeniyle public NOX listener yalnız wildcard bind sunuyor, bu yüzden listener exposure uygulama/deployment sorumluluğunda.
- Açık işler: general concurrent provider/scrape snapshot ve production listener deployment guidance.

#### NOX 2.2.38 uyumluluk dilimi — 2026-11-21

- [x] İzole resmî NOX `2.2.38` arşivi ve tam kaynak SHA doğrulandı. CI pini güncellendi.
- [x] Formatter, optional float, import edilen enum payload ve QBE sınıf/TaskLocal aktarımı pozitif regresyona çevrildi.
- [x] Gerçek scrape fixture'ı IPv4 loopback kullanıyor. Uygulama için loopback ve açık erişim yapılandırması belgelendi.
- [x] İç içe sözlükte join sonrası görünürlük ve CAS korumalı 2 × 1.000 yazma iki backend'de denetlendi.
- [x] [CI run #16](https://github.com/mburakmmm/pulse/actions/runs/44891047883) tüm dokuz işi geçti. Windows x64 redirected output QBE ve LLVM ile byte-exact geçti ve `NOX-IO-001` kapatıldı.
- [x] `ConcurrentMeterProvider` için ortak kayıt/toplama kilidi, scope sınırı ve kullanıcılara join sonrasında açıkça kapatma eklendi.
- [x] Üç kayıt işçisi ve bir scrape işçisi ile bounded overflow, tam toplamlar, kayıt arasında snapshot ve kapanış sonrası eski handle engeli yerelde doğrulandı.
- [x] Concurrent provider ve scrape kapıları [CI run #17](https://github.com/mburakmmm/pulse/actions/runs/45024714272) ile dört platformda QBE ve LLVM üzerinde geçti. Dokuz CI işi de başarılı.
- [ ] Canlı HTTP handler sahipliği ve join bilgisi `NOX-HTTP-005` kapsamında açık. Gerçek HTTP fixture bağımsız snapshot kullanıyor.
- Kanıtlar [uyumluluk denetimi](docs/nox-upgrade-analysis-2.2.38.md) ve [NOX limitasyon kaydı](docs/nox-limitations.md) içinde.

#### NOX 2.2.70 uyumluluk dilimi — 2026-11-25

- [x] NOX pini `2.2.70` ve tam kaynak commit'ine taşındı.
- [x] Üç upstream düzeltmesi için pozitif QBE/LLVM fixture'ları çekirdek CI'a bağlandı.
- [x] Task-await ve boş channel-receive cancellation yollarında span cleanup doğrulandı.
- [x] Üst düzey Optional ve bağlantı limitli HTTP `serve` davranışı tasarım sınırı olarak kayıtlı.
- [x] Yeni pinin çapraz platform CI sonucu [CI run #23](https://github.com/mburakmmm/pulse/actions/runs/45762058875) ile tamamlandı. Dokuz iş başarılı.
- Manifest/release: manifest hâlâ yayımlanmış taban `0.2.0`; `v0.3.0` tag/release artefaktı yok.
- Commit/tag: uygulama commit'i `8d01f51e6d1a6adb816c0e8cf5c24ac4830f17ec`; tag yok.

#### NOX 2.2.107 limitasyon denetimi — 2026-11-28

- [x] Kurulu derleyici, son yayımlanan tag ve kaynak commit eşleştirildi. macOS ARM64 üzerinde LLVM ve QBE yetenek denetimleri geçti.
- [x] NUL karşılaştırması 2.2.77 kaynak düzeltmesine bağlandı ve 2.2.107 üzerinde kapalı olarak doğrulandı. 2.2.70 CI pini için önlem korunuyor.
- [x] Hosted QBE zamanlayıcısı, worker girişine göre modül durumu ve devam eden tasarım sınırları [limitasyon kaydında](docs/nox-limitations.md) güncellendi.

#### NOX 2.9.0 entegrasyonu — 2026-12-11

- [x] Resmî 2.9.0 arşivini, kurulu ikilinin checksum eşitliğini ve dört CI hedefinin sürüm varlıklarını doğrula.
- [x] Ara sürümleri incele ve kapatılan NOX maddelerini tekrarlanabilir LLVM/QBE testleriyle [limitasyon kaydına](docs/nox-limitations.md) işle.
- [x] Paketli OTLP histogram alanlarını, yinelenen `Retry-After` korumasını ve isteğe bağlı akış hedefi IP sabitlemesini entegre et.
- [x] 2.9.0 pinli dört platform CI sonucunu [platform matrisine](docs/platform-support.md) ekle. [CI #65](https://github.com/mburakmmm/pulse/actions/runs/48777628784)

#### NOX 2.2.126 entegrasyonu — 2026-11-30

- [x] Yeni sürüm ve kaynak SHA'sı sabitlendi. macOS ARM64 arşivi sağlama toplamıyla doğrulandı.
- [x] `NOX-TYPE-004` (2.2.114), `NOX-TYPE-002` (2.2.117) ve `NOX-STR-002` (2.2.77) pozitif QBE ve LLVM testlerine bağlandı.
- [x] Tam bayt karşılaştırmasının ortaya çıkardığı signed zero seri anahtarı uyumsuzluğu skaler float ve float dizileri için düzeltildi.
- [x] Yerel çekirdek testleri ve yetenek denetimleri macOS ARM64 üzerinde QBE ve LLVM ile geçti.
- [x] [CI run #27](https://github.com/mburakmmm/pulse/actions/runs/46459120337) ile dört platform ve dokuz iş doğrulandı.

### `v0.7.0` / Faz 7

- Geliştirme kapısı 2026-12-03’te geçti. Trace ve kümülatif metrik encoder’ları OTLP v1.11.1 şemasına göre doğrulandı.
- [CI #46](https://github.com/mburakmmm/pulse/actions/runs/47165374652) için doğrulanan commit `a134815966b4c71fd9b41ccf8ada8ce5c479ee21`. Dört platformun çekirdek paketleri dahil 10 iş geçti.
- `scripts/run-otlp-conformance.sh` sabit NOX 2.2.126 ile QBE ve LLVM çıktısını bağımsız `protoc 36.2` fixture’larıyla karşılaştırdı. Yanlış encoder yapılandırması, hassas özniteliklerin filtrelenmesi ve tam yük sınırı regresyonları doğrulandı.
- Histogram kovaları geçerli unpacked protobuf alanları kullanıyor. HTTP aktarımı ve gerçek Collector doğrulaması Faz 8’de. Bu kayıt geliştirme kapısını belgeliyor. Paket manifesti `0.2.0`.

### `v0.8.0` / Faz 8

- Geliştirme kapısı 2026-12-05’te geçti. [CI #56](https://github.com/mburakmmm/pulse/actions/runs/47524908992), `f31184bc5343d4b66709d955605bf9b2d070663c` için 10 işi tamamladı. LLVM ve QBE çekirdek testleri macOS ARM64, Linux x64, Linux ARM64 ve Windows x64 üzerinde geçti.
- [Collector işi](https://github.com/mburakmmm/pulse/actions/runs/47524908992/job/145689179396), NOX 2.2.126 ile iki backend’in trace ve kümülatif metrik kayıtlarını identity ve gzip modlarında doğruladı. İki backend de 60 saniyelik kesintide retry sınırını, toparlanmayı ve gizlilik filtresini geçti.
- NOX enum varsayılan parametre kısıtı, iki sürümün derleyici çıktısıyla [limitasyon kaydında](docs/nox-limitations.md) belgelendi. Gzip, sıkıştırma öncesi 4 MiB üst sınır ve aktarım öncesi yapılandırılan gövde sınırını uyguluyor.
- Bu kayıt geliştirme kapısını belgeliyor. Paket manifesti `0.2.0`.
