---
title: Gerçek Gökyüzünden Gelen Hava, Savaş Kuralı Olan Meteoroloji
description: Iltonggi'nin her bölgenin gerçek havasını indirip savaş değiştiricisi olarak nasıl kullandığı ve hava alınamadığında ne olduğu.
slug: weather-from-the-real-sky
lang: tr
translation_of: ko
copy_review: Iris 2026-12-19
date: 2026-12-20
published: 2026-12-20T17:07:00+09:00
---

Iltonggi'nin haritasında mevsimler geçer, ama mevsimleri belirleyen yalnızca oyun içi takvim değildir. Uygulama çevrimiçiyken her bölgenin gerçek havasını indirir ve bu değer savaş değiştiricilerine eklenir. Bu yazı, bu havanın nereden geldiğini, nerede kullanıldığını ve alınamadığında neye dönüştüğünü kaydeder. Değerler geliştirmeden gelir ve değişebilir; bu bir yön, sabit bir kural değil.

## Hava nereden gelir

Uygulama çevrimiçiyken iltonggi.ipe.rest üzerinde duran tek bir genel dosyayı indirir. Bu dosya oyundaki 24 kasabanın havasını toplar, saatte bir güncellenir. Uygulama doğrudan bir hava sağlayıcısına bağlanmaz; veriyi önce biz çeker ve herkese aynı dosya olarak dağıtırız. Böylece aynı anda aynı kasabaya bakan iki kişi aynı havayı görür. Hava verisinin kaynağı MET Norway'dır ve açık lisansla sunulur.

## Hava ne yapar

Hava bir fon değil, kuralların bir parçasıdır. Gerçek havanın savaşı etkilediği bir maçta, saldırılan kasabanın o günkü havası savaş değiştiricilerine eklenir. Örneğin kışın mevsim değiştiricisi, soğuk donanımı olmayan saldırıya karşı, savunmanın lehine işler. Yani rüzgârlı ve yağmurlu bir gün ile açık bir gün, aynı birliklerle farklı sonuçlar doğurabilir. Ancak bu bir sonucu tersine çeviren bir güç değil, zaten belirlenmiş bir hesaba eklenen tek bir değerdir.

## Hava alınamadığında

Hava isteğe bağlıdır. Oyunun temel özellikleri çevrimdışı da çalışır ve hava yalnızca çevrimiçiyken, üstelik isteğe bağlı olarak kullanılır. Dosya alınamazsa oyun açık hava gösterir ve her zamanki gibi çalışır. Çevrimdışıyken ya da dosya eskimişse de aynıdır. Son alınan hava cihazda geçici olarak saklanır ve uygulamayı silince birlikte gider. Havanın olmaması seni hiçbir zaman oynamaktan alıkoymaz.

## Mevsim ve hava ayrı katmanlardır

Mevsim ve hava farklı yerlerden gelir. Mevsimi gerçek tarih belirler ve o mevsim saldırılan kasabanın değiştiricilerine eklenir. Havayı ise genel dosya belirler. Bu yüzden kış günü açık, yaz günü yağmurlu olabilir. İki değer ayrı ayrı hesaplanır ve tek bir savaş değiştiricisinde birleşir. Hangisinin daha ağır bastığını önceden söylemek zordur ve maçtan maça değişebilir.

## Sık sorulan sorular (FAQ)

### Hava alınamazsa oyun zarar görür mü?

Hayır. Temel özellikler çevrimdışı da çalışır ve hava yalnızca çevrimiçiyken isteğe bağlı kullanılır. Alınamazsa oyun yalnızca açık hava gösterir.

### Uygulama konumumu gönderiyor mu?

Hayır. Uygulama konum bilgisi göndermez ve doğrudan bir hava sağlayıcısına bağlanmaz. Yalnızca önceden topladığımız genel dosyayı indirir.

### Herkes aynı havayı mı görür?

Evet. Genel dosya 24 kasabanın havasını saatte bir toplar ve tüm kullanıcılar için aynıdır.

## Son olarak

Havayı kurallara kattık, çünkü aynı harita gökyüzü farklı olduğunda başka bir maça dönüşür. Ancak ağırlığını küçük tuttuk. Hava maçı birazcık yatırır; onu senin yerine karara bağlamaz.

// Bugünün gökyüzü fon değil. Kuralların bir satırıdır.
