---
title: Mengapa satu perintah rekrut memberi jumlah berbeda?
description: Bagaimana Iltonggi menghitung berapa pasukan dari satu perintah rekrut, dari penduduk dan suasana hati, dan mengapa berbeda antar kota.
slug: how-many-troops-one-order
lang: id
date: 2027-01-03
copy_review: Iris 2026-12-31
translation_of: en
---

Kamu menekan Rekrut di dua kota pada giliran yang sama, dan satu kota memberi lebih banyak pasukan daripada yang lain. Tidak ada yang salah: jumlah yang dibawa satu perintah dihitung dari kota itu sendiri. Tulisan ini mencatat bagaimana jumlah itu dihitung. Angkanya masih dalam pengembangan dan bisa berubah.

## Perintahnya sama, hasilnya tidak

Perintah rekrut tidak memberimu jumlah pasukan yang tetap. Ia menarik dari penduduk kota, dan suasana hati kota menentukan berapa banyak dari penduduk itu yang menyahut. Jadi kota besar dengan suasana hati baik membawa lebih banyak dari satu perintah daripada kota kecil dengan suasana hati buruk, meski kamu memakai tindakan dan perintah yang sama di keduanya.

## Penduduk, suasana hati, dan rasio

Jumlah dasar adalah penduduk kota dikali sebuah rasio lalu dikali pengali suasana hati, dan setiap tingkat pembangunan menambah 10 persen. Dalam nilai pengembangan rasionya 0,3, jadi kota berpenduduk 20 yang belum dibangun akan memberi 6 sebelum suasana hati dihitung. Pengali suasana hati naik seiring suasana hati kota: 1,2 pada 80 atau lebih, 1,0 dari 40 sampai 79, 0,5 dari 20 sampai 39, dan 0,25 di bawah 20. Kota berpenduduk 20 yang gembira karena itu memberi 7, dan yang bersungut hanya 1 (pecahan dibuang).

Di atas itu ada dua batas. Hasilnya tidak pernah lebih dari penduduk kota dan tidak pernah kurang dari 1, sehingga kota kecil atau muram pun memberi sesuatu. Jumlah yang bisa ditampung sebuah kota dibatasi 99 pasukan, jadi kota yang sudah dekat batas itu punya sedikit ruang untuk apa yang ditambah perintah.

## Membaca satu perintah sebelum memberinya

Karena jumlahnya datang dari kota, kamu bisa menilai perintah sebelum menekannya. Lihat penduduk dan suasana hati kota, bukan hanya garnisunnya. Jika kamu membangun kota, atau perjamuan menaikkan suasana hatinya ke jenjang berikutnya, perintah rekrut pada giliran yang sama bisa membawa lebih banyak. Namun perintah itu sendiri menurunkan penduduk dan suasana hati kota, jadi menekannya berulang kali membawa lebih sedikit. Di papan dengan tindakan sedikit, itu sering jadi beda antara mendesak sekarang atau menunggu satu giliran.

## Tanya jawab

### Mengapa dua kota memberi jumlah berbeda?

Karena jumlahnya datang dari penduduk dan suasana hati masing-masing kota. Perintah yang sama membawa lebih banyak dari kota yang lebih besar atau bersuasana hati lebih baik.

### Berapa rasionya?

Dalam nilai pengembangan dasarnya adalah penduduk dikali 0,3, ditambah 10 persen per tingkat pembangunan, lalu pengali suasana hati yang bergerak dari 0,25 sampai 1,2. Hasilnya tidak pernah melebihi penduduk kota dan tidak pernah di bawah 1.

### Adakah batas atas?

Sebuah kota bisa menampung paling banyak 99 pasukan. Kota yang sudah di atau dekat batas itu punya sedikit ruang untuk ditambah perintah.

// Satu perintah, ditarik dari kota yang memberinya.
