function $(id) {
  return document.getElementById(id);
}

const MAKS_MANUAL = 500;

let umur = 40;
let fase = 0;
let daftarFase = [];
let dataBulan = [];
let putarAktif = false;
let timerTunda = null;
let nomorPermintaan = 0;
let gambarDepan = "A";
let faseTampil = -1;
let umurTampil = -1;
let bulanAktif = "";
let sibuk = false;
let antri = false;

const hematGerak = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const JUMLAH_BINGKAI = 10;
const JEDA_BINGKAI = 90;
const LANGKAH_PUTAR = 3;

function umurMaks() {
  return daftarFase[daftarFase.length - 1].umur[1];
}

function faseDariUmur(u) {
  for (let i = 0; i < daftarFase.length; i++) {
    if (u <= daftarFase[i].umur[1]) return i;
  }
  return daftarFase.length - 1;
}

function teksUmur(u) {
  const hariPindah = daftarFase[0].umur[1];
  if (u <= hariPindah) return "hari ke-" + Math.round(u) + " sejak sebar";
  return Math.round(u - hariPindah) + " hari setelah tanam";
}

function tampilkanUmur(u) {
  $("umur").value = u;
  $("v_umur").textContent = "hari ke-" + Math.round(u);
  const hariPindah = daftarFase[0].umur[1];
  $("v_hst").textContent = u <= hariPindah ? "(sejak benih disebar)" : "(" + teksUmur(u) + ")";
}

function aturZonaHujan() {
  const slider = $("hujan");
  const maks = Number(slider.max);
  const hujan = Number(slider.value);
  let butuh = 0;
  if (daftarFase.length) {
    const f = daftarFase[fase];
    butuh = bulanAktif ? f.kebutuhan_air_bulan[bulanAktif] : f.kebutuhan_air;
  }
  const ambang = Number(slider.dataset.ambang);
  const batas = Number(slider.dataset.batas);

  function posisi(nilai) {
    return Math.min(1, nilai / maks);
  }
  function persen(nilai) {
    return (posisi(nilai) * 100).toFixed(1) + "%";
  }

  slider.style.setProperty("--zona", "linear-gradient(to right, #b5793a 0%, #7cb855 " + persen(butuh) +
    ", #7cb855 " + persen(ambang) + ", #3d7fd0 " + persen(batas) + ", #2a5ba3 100%)");

  const tanda = $("tanda");
  tanda.innerHTML = "";
  const lebar = tanda.clientWidth || 300;
  const daftarTanda = [[butuh, "ETc " + Math.round(butuh)], [ambang, String(ambang)], [batas, String(batas)]];
  daftarTanda.forEach(function ([nilai, teks], i) {
    if (i === 0 && (posisi(ambang) - posisi(nilai)) * lebar < 36) teks = "";
    const span = document.createElement("span");
    span.style.left = "calc(8px + " + posisi(nilai).toFixed(4) + " * (100% - 16px))";
    span.textContent = teks;
    tanda.appendChild(span);
  });

  let nama = "Cukup air";
  let kelas = "cukup";
  if (hujan < butuh) {
    nama = "Kurang air";
    kelas = "kering";
  } else if (hujan > ambang) {
    nama = "Terlalu basah";
    kelas = "basah";
  }
  $("zona").textContent = nama;
  $("zona").className = "zona " + kelas;
  $("zona").title = "Kebutuhan air fase ini " + Math.round(butuh) + " mm/bulan; di atas " + ambang + " mm mulai terlalu basah";
}

function buatQuery(u) {
  let query = "umur=" + u + "&hujan=" + $("hujan").value;
  if (bulanAktif) query += "&bulan=" + encodeURIComponent(bulanAktif);
  return query;
}

function tunggu(ms) {
  return new Promise(function (selesai) {
    setTimeout(selesai, ms);
  });
}

function ambilGambar(url) {
  return fetch(url)
    .then(function (jawaban) {
      if (!jawaban.ok) throw Error("render gagal");
      return jawaban.blob();
    })
    .then(function (berkas) {
      return URL.createObjectURL(berkas);
    });
}

function pasangGambar(img, alamat) {
  const lama = img.dataset.blob;
  img.src = alamat;
  img.dataset.blob = alamat;
  if (lama) URL.revokeObjectURL(lama);
}

function tampilkanPudar(url, nomor) {
  return new Promise(function (selesai) {
    const belakang = $(gambarDepan === "A" ? "gambarB" : "gambarA");
    const depan = $(gambarDepan === "A" ? "gambarA" : "gambarB");
    belakang.onload = function () {
      if (nomor === nomorPermintaan) {
        belakang.style.opacity = 1;
        depan.style.opacity = 0;
        gambarDepan = gambarDepan === "A" ? "B" : "A";
        $("status").textContent = "";
      }
      selesai();
    };
    belakang.onerror = function () {
      if (nomor === nomorPermintaan) $("status").textContent = "Gagal merender gambar.";
      selesai();
    };
    const lama = belakang.dataset.blob;
    delete belakang.dataset.blob;
    belakang.src = url;
    if (lama) URL.revokeObjectURL(lama);
  });
}

async function tampilkanLangsung(url, nomor) {
  try {
    const alamat = await ambilGambar(url);
    if (nomor !== nomorPermintaan) {
      URL.revokeObjectURL(alamat);
      return;
    }
    pasangGambar($(gambarDepan === "A" ? "gambarA" : "gambarB"), alamat);
    $("status").textContent = "";
  } catch (galat) {
    if (nomor === nomorPermintaan) $("status").textContent = "Gagal merender gambar.";
  }
}

async function animasiTumbuh(nomor, umurLama) {
  let [mulai, akhir] = daftarFase[fase].umur;
  if (umurLama > mulai && umurLama < akhir) mulai = umurLama;
  const depan = $(gambarDepan === "A" ? "gambarA" : "gambarB");

  const daftarUmur = [];
  const permintaan = [];
  for (let k = 1; k <= JUMLAH_BINGKAI; k++) {
    const t = k / JUMLAH_BINGKAI;
    const halus = 1 - (1 - t) * (1 - t);
    const u = Math.round((mulai + (akhir - mulai) * halus) * 10) / 10;
    daftarUmur.push(u);
    permintaan.push(ambilGambar("/render.png?" + buatQuery(u)));
  }

  for (let k = 0; k < permintaan.length; k++) {
    let alamat;
    try {
      [alamat] = await Promise.all([permintaan[k], tunggu(JEDA_BINGKAI)]);
    } catch (galat) {
      if (nomor === nomorPermintaan) await tampilkanPudar("/render.png?" + buatQuery(umur), nomor);
      return;
    }
    if (nomor !== nomorPermintaan) {
      URL.revokeObjectURL(alamat);
      permintaan.slice(k + 1).forEach(function (p) {
        p.then(URL.revokeObjectURL).catch(function () {});
      });
      return;
    }
    pasangGambar(depan, alamat);
    tampilkanUmur(daftarUmur[k]);
  }
  $("status").textContent = "";
}

function tampilkanInfo(hasil) {
  const kondisi = hasil.kondisi;
  $("badge").textContent = "Fase " + (kondisi.fase + 1) + ": " + kondisi.nama + " · " + teksUmur(umur);
  $("o_indeks").textContent = kondisi.indeks_kondisi + "/100";
  $("o_daun").textContent = kondisi.jumlah_daun;
  $("o_mutu").textContent = kondisi.kategori_simulasi;
  $("o_ciri").textContent = kondisi.ciri;

  $("o_catatan").innerHTML = "";
  for (const kalimat of kondisi.catatan) {
    const li = document.createElement("li");
    li.textContent = kalimat;
    $("o_catatan").appendChild(li);
  }

  $("o_node").textContent = "Jumlah node: " + hasil.jumlah_node;
  $("o_tree").textContent = tulisPohon(hasil.scene_graph, 0);
}

function tampilkanGagal() {
  for (const id of ["o_indeks", "o_daun", "o_mutu", "o_ciri", "o_node", "o_tree"]) {
    $(id).textContent = "-";
  }
  $("o_catatan").textContent = "Informasi simulasi gagal dimuat.";
}

function perbarui(cara) {
  $("v_hujan").textContent = $("hujan").value;
  fase = faseDariUmur(umur);
  aturZonaHujan();
  nomorPermintaan = nomorPermintaan + 1;
  const nomor = nomorPermintaan;
  const query = buatQuery(umur);

  $("status").textContent = "Merender...";
  const umurLama = umurTampil;
  umurTampil = umur;
  let selesai;
  if (cara === "tumbuh" && !hematGerak) {
    selesai = animasiTumbuh(nomor, umurLama);
  } else {
    tampilkanUmur(umur);
    const url = "/render.png?" + query + "&t=" + Date.now();
    selesai = cara === "langsung" ? tampilkanLangsung(url, nomor) : tampilkanPudar(url, nomor);
  }
  faseTampil = fase;
  $("unduh").href = "/render.png?" + query;

  document.querySelectorAll(".chip").forEach(function (tombol, i) {
    tombol.classList.toggle("on", i === fase);
  });
  $("prev").disabled = fase <= 0;
  $("next").disabled = fase >= daftarFase.length - 1;

  fetch("/api/info?" + query)
    .then(function (jawaban) {
      if (!jawaban.ok) throw Error("API gagal");
      return jawaban.json();
    })
    .then(function (hasil) {
      if (nomor === nomorPermintaan) tampilkanInfo(hasil);
    })
    .catch(function () {
      if (nomor === nomorPermintaan) tampilkanGagal();
    });

  return selesai;
}

function tulisPohon(node, tingkat) {
  let teks = "  ".repeat(tingkat) + node.nama;
  if (node.kali > 1) teks += " x" + node.kali;
  teks += "\n";
  for (const anak of node.anak || []) {
    teks += tulisPohon(anak, tingkat + 1);
  }
  return teks;
}

function pilihFase(nomor) {
  nomor = Math.max(0, Math.min(daftarFase.length - 1, nomor));
  umur = daftarFase[nomor].umur[1];
  const naik = nomor > faseTampil || (nomor === faseTampil && umur > umurTampil);
  perbarui(naik ? "tumbuh" : "pudar");
}

async function perbaruiUmur() {
  if (sibuk) {
    antri = true;
    return;
  }
  sibuk = true;
  do {
    antri = false;
    await perbarui("langsung");
  } while (antri);
  sibuk = false;
}

$("umur").addEventListener("input", function () {
  hentikanPutar();
  umur = Number($("umur").value);
  $("v_umur").textContent = "hari ke-" + umur;
  perbaruiUmur();
});

function hentikanPutar() {
  putarAktif = false;
  $("play").innerHTML = "&#9654; Putar pertumbuhan";
}

async function putar() {
  putarAktif = true;
  $("play").innerHTML = "&#9208; Jeda";
  if (umur >= umurMaks()) umur = 0;
  while (putarAktif && umur < umurMaks()) {
    umur = Math.min(umurMaks(), umur + LANGKAH_PUTAR);
    await Promise.all([perbarui("langsung"), tunggu(60)]);
  }
  hentikanPutar();
}

$("prev").onclick = function () {
  hentikanPutar();
  pilihFase(fase - 1);
};

$("next").onclick = function () {
  hentikanPutar();
  pilihFase(umur < daftarFase[fase].umur[1] ? fase : fase + 1);
};

$("play").onclick = function () {
  if (putarAktif) {
    hentikanPutar();
  } else {
    putar();
  }
};

function isiPilihan(id, daftarNilai) {
  const select = $(id);
  const nilaiLama = select.value;
  for (const opsi of select.querySelectorAll("option:not([value=''])")) {
    opsi.remove();
  }
  for (const nilai of daftarNilai) {
    const opsi = document.createElement("option");
    opsi.value = nilai;
    opsi.textContent = nilai;
    select.appendChild(opsi);
  }
  if (daftarNilai.includes(nilaiLama)) select.value = nilaiLama;
}

function unik(daftar) {
  return [...new Set(daftar)];
}

function aturModeManual() {
  const slider = $("hujan");
  if (Number(slider.max) === MAKS_MANUAL) return false;
  const perluTurun = Number(slider.value) > MAKS_MANUAL;
  slider.max = MAKS_MANUAL;
  if (perluTurun) slider.value = MAKS_MANUAL;
  return perluTurun;
}

function aturSumber(baris) {
  if (baris) {
    $("o_sumber").textContent = baris.sumber;
  } else {
    $("o_sumber").textContent = "Mode manual: curah hujan diatur dengan slider.";
  }
  $("ketdata").title = $("ketdata").textContent;
}

function terapkanData() {
  const tahun = $("tahun").value;
  const kecamatan = $("kecamatan").value;
  const bulan = $("bulan").value;
  const baris = dataBulan.find(function (r) {
    return r.tahun === tahun && r.wilayah === kecamatan && r.bulan === bulan;
  });

  const bulanLama = bulanAktif;
  bulanAktif = "";
  if (!baris) {
    const nilaiTurun = aturModeManual();
    $("ketdata").textContent = "Pilih bulan untuk memakai data BPS, atau atur slider secara manual (0-" + MAKS_MANUAL + " mm).";
    aturSumber(null);
    aturZonaHujan();
    if (nilaiTurun || bulanLama) perbarui();
    return;
  }

  const nilai = Number(baris.curah_hujan_mm);
  const tidakValid = baris.curah_hujan_mm.trim() === "" || !Number.isFinite(nilai) || nilai < 0 || nilai > 5000;
  if (tidakValid) {
    $("ketdata").textContent = "Data tidak valid atau di luar batas teknis.";
    return;
  }

  $("hujan").max = Math.max(MAKS_MANUAL, Math.ceil(nilai));
  $("hujan").value = nilai;
  bulanAktif = baris.bulan;
  $("ketdata").textContent = baris.bulan + " " + baris.tahun + ", Kec. " + baris.wilayah + ": " +
    baris.curah_hujan_mm + " mm (rata-rata " + baris.jumlah_stasiun + " stasiun, " + baris.status_data + ")";
  aturSumber(baris);
  perbarui();
}

$("tahun").addEventListener("change", function () {
  const barisTahunIni = dataBulan.filter(r => r.tahun === $("tahun").value);
  isiPilihan("kecamatan", unik(barisTahunIni.map(r => r.wilayah)));
  terapkanData();
});
$("kecamatan").addEventListener("change", terapkanData);
$("bulan").addEventListener("change", terapkanData);

$("hujan").addEventListener("input", function () {
  $("bulan").value = "";
  bulanAktif = "";
  aturModeManual();
  $("ketdata").textContent = "Mode manual (0-" + MAKS_MANUAL + " mm).";
  aturSumber(null);
  aturZonaHujan();
  $("v_hujan").textContent = $("hujan").value;

  clearTimeout(timerTunda);
  timerTunda = setTimeout(perbarui, 120);
});

$("bukaScene").onclick = () => $("dlgScene").showModal();
$("bukaModel").onclick = () => $("dlgModel").showModal();

async function mulai() {
  const [fases, data] = await Promise.all([
    fetch("/api/fase").then(r => r.json()),
    fetch("/api/data").then(r => r.json()),
  ]);
  daftarFase = fases;
  dataBulan = data;

  fases.forEach(function (f, i) {
    const tombol = document.createElement("button");
    tombol.className = "chip";
    tombol.title = f.nama;
    tombol.innerHTML = "<b>" + f.no + "</b><br>" + f.nama.replace(/ dan .*/, "");
    tombol.onclick = function () {
      hentikanPutar();
      pilihFase(i);
    };
    $("chips").appendChild(tombol);
  });

  const daftarTahun = unik(data.map(r => r.tahun)).sort().reverse();
  isiPilihan("tahun", daftarTahun);
  isiPilihan("kecamatan", unik(data.filter(r => r.tahun === daftarTahun[0]).map(r => r.wilayah)));
  isiPilihan("bulan", unik(data.map(r => r.bulan)));

  terapkanData();
  $("umur").max = umurMaks();
  pilihFase(0);
}

mulai().catch(function () {
  $("status").textContent = "Data awal gagal dimuat. Muat ulang halaman.";
});
