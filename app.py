import numpy as np
import pandas as pd
import streamlit as st

# Streamlit Sayfa Ayarları
st.set_page_config(
    page_title="Offshore Rüzgar Türbini Optimizasyonu", layout="wide"
)

st.title("⚡ Offshore Türbin Bakım ve Rota Optimizasyonu")
st.write(
    "Bu araç, türbin koordinatlarına göre en verimli günlük rotaları ve"
    " maliyetleri hesaplar."
)

# 1. Dosya Yükleme Ekranı
uploaded_file = st.file_uploader(
    "Lütfen Türbin Koordinat Excel Dosyanızı Yükleyin (örn: BorLocation3.xlsx)",
    type=["xlsx"],
)

# 2. Yan Menüden Parametreleri Alma
st.sidebar.header("🎛️ Operasyonel Parametreler")
daily_vessel_cost = st.sidebar.number_input(
    "Günlük Tekne/Ekip Kiralama Ücreti ($)", value=6000, step=500
)
daily_capacity = st.sidebar.slider(
    "Bir Ekibin Günde Gezebileceği Maksimum Türbin", 1, 5, 3
)

if uploaded_file is not None:
  # Veriyi oku
  df = pd.read_excel(uploaded_file)
  df.columns = df.columns.str.strip()

  st.success("Veri başarıyla yüklendi!")

  if st.button("🚀 Optimizasyonu Başlat"):
    # Hesaplama Mantığı
    coords = df[['Easting', 'Northing']].values
    n = len(df)
    base_port = np.array(
        [df['Easting'].min() - 5000, df['Northing'].min() - 5000]
    )

    unassigned = list(range(n))
    current_pos = base_port
    schedule = []
    day = 1

    while unassigned:
      distances_to_current = [
          np.linalg.norm(coords[i] - current_pos) for i in unassigned
      ]
      sorted_indices = [unassigned[i] for i in np.argsort(distances_to_current)]

      day_batch_indices = sorted_indices[:daily_capacity]
      batch_coords = coords[day_batch_indices]

      best_route = []
      curr = base_port
      remaining_batch = list(range(len(day_batch_indices)))
      total_distance = 0

      while remaining_batch:
        next_idx = min(
            remaining_batch,
            key=lambda idx: np.linalg.norm(batch_coords[idx] - curr),
        )
        total_distance += np.linalg.norm(batch_coords[next_idx] - curr)
        curr = batch_coords[next_idx]
        best_route.append(day_batch_indices[next_idx])
        remaining_batch.remove(next_idx)

      total_distance += np.linalg.norm(curr - base_port)

      schedule.append({
          'Gün': day,
          'Türbin Sayısı': len(best_route),
          'Ziyaret Edilecek Lokasyonlar': ', '.join(
              df['Location'].iloc[best_route].astype(str).tolist()
          ),
          'Toplam Mesafe (km)': round(total_distance / 1000.0, 2),
          'Günlük Maliyet ($)': daily_vessel_cost,
      })

      for idx in day_batch_indices:
        unassigned.remove(idx)

      current_pos = base_port
      day += 1

    result_df = pd.DataFrame(schedule)

    # Sonuçları ekranda gösterme
    st.subheader("📅 Günlük Optimizasyon ve Rota Planı")
    st.dataframe(result_df)

    # Özet Metrikler
    total_days = len(result_df)
    total_cost = result_df['Günlük Maliyet ($)'].sum()

    col1, col2 = st.columns(2)
    col1.metric("Toplam Operasyon Süresi", f"{total_days} Gün")
    col2.metric("Toplam Tahmini Maliyet", f"${total_cost:,.0f}")