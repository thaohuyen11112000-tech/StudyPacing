<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Dashboard Thống Kê - StudyPacing</title>
    <link rel="icon" type="image/png" href="/static/logo.png">
    <link rel="manifest" href="/manifest.json">
    <meta name="theme-color" content="#10b981">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="default">
    <link rel="apple-touch-icon" href="/static/logo.png">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        :root {
            --bg-mist: #F4F8FB;
            --pastel-blue: #A0C4FF;
            --pastel-blue-soft: #EAF2FF;
            --pastel-green: #A8E6CF;
            --pastel-mint: #B8F2E6;
            --pastel-mint-soft: #E8FBF7;
            --text-deep: #2B4C59;
        }
        body {
            background-color: var(--bg-mist);
            color: var(--text-deep);
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        .navbar-sp {
            background-color: #FFFFFF;
            border-bottom: 2px solid var(--pastel-blue-soft);
        }
        .nav-link {
            color: var(--text-deep) !important;
            font-weight: 500;
            border-radius: 10px;
            padding: 8px 16px !important;
            transition: all 0.2s;
        }
        .nav-link:hover {
            background-color: var(--pastel-mint-soft);
        }
        .nav-link.active {
            background: linear-gradient(135deg, var(--pastel-blue), var(--pastel-mint)) !important;
            color: #1D3B47 !important;
            font-weight: 600;
        }
        .banner-golden-hour {
            background-color: var(--pastel-mint-soft);
            border: 1px solid var(--pastel-mint);
            border-left: 6px solid var(--pastel-green);
            border-radius: 14px;
            color: var(--text-deep);
        }
        .card-sp {
            background-color: #FFFFFF;
            border: 1px solid #E3EEF5;
            border-radius: 18px;
            box-shadow: 0 6px 18px rgba(160, 196, 255, 0.16);
        }
        .badge-user {
            background-color: var(--pastel-blue-soft);
            color: #2A527A;
            border: 1px solid var(--pastel-blue);
        }
    </style>
</head>
<body>

    <nav class="navbar navbar-expand-lg navbar-sp shadow-sm py-2">
        <div class="container">
            <a class="navbar-brand d-flex align-items-center gap-2 text-decoration-none me-3" href="/">
                <img src="/static/logo.png" alt="StudyPacing Logo" style="height: 40px; width: auto;">
                <span style="font-size: 1.35rem; font-weight: 800; letter-spacing: -0.4px; font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; display: inline-flex; align-items: center;">
                    <span style="color: #0f4c3a;">Study</span><span style="color: #10b981;">Pacing</span>
                </span>
            </a>
            <div class="navbar-nav ms-auto align-items-center gap-2 flex-row flex-wrap">
                <button type="button" data-pwa-install-btn class="btn btn-sm fw-semibold rounded-pill px-3 d-none"
                        style="background-color: #ecfdf5; color: #047857; border: 1px solid #6ee7b7;">
                    📲 Cài đặt App
                </button>
                <a class="nav-link" href="/">Pomodoro & Task</a>
                <a class="nav-link active" href="/dashboard">Dashboard</a>
                <a class="nav-link text-danger" href="/logout">Đăng xuất</a>
            </div>
        </div>
    </nav>

    <div class="container mt-4 mb-5">
        <div class="d-flex justify-content-between align-items-center mb-4">
            <div>
                <h3 class="mb-1 fw-bold" style="color: #2B4C59;">Thống Kê Hiệu Suất Tự Học</h3>
                <p class="text-muted mb-0 small">Theo dõi nhịp độ tập trung và tối ưu khung giờ học hiệu quả nhất</p>
            </div>
            <div class="d-flex align-items-center gap-2 flex-wrap">
                <a href="/api/export/csv?user_id={{ user_id }}" class="btn btn-sm fw-semibold px-3 py-2 rounded-pill" style="background-color: #A8E6CF; color: #1B4332; border: 1px solid #88D4B4;">
                    Xuất Báo Cáo CSV
                </a>
                <a href="/api/export/pdf?user_id={{ user_id }}" class="btn btn-sm fw-semibold px-3 py-2 rounded-pill" style="background-color: #A0C4FF; color: #1D3B47; border: 1px solid #7FB0FF;">
                    Xuất Báo Cáo PDF
                </a>
                <span class="badge badge-user fs-6 px-3 py-2 rounded-pill">{{ username }}</span>
            </div>
        </div>

        <div class="banner-golden-hour p-3 mb-4 shadow-sm d-flex align-items-center">
            <div>
                <span class="fw-bold" style="color: #2B4C59;">Khung Giờ Vàng Tập Trung Nhất: </span>
                {% if golden_hour %}
                    <span class="badge fs-6 mx-1" style="background-color: #A8E6CF; color: #1B4332;">
                        {{ golden_hour.khoang_thoi_gian }}
                    </span>
                    <span>(Tổng <strong>{{ golden_hour.tong_so_phut }} phút</strong> qua {{ golden_hour.so_phien_hoc }} phiên học)</span>
                {% else %}
                    <span>Chưa có dữ liệu phiên học để xác định khung giờ vàng.</span>
                {% endif %}
            </div>
        </div>

        {% if hour_labels | length == 0 %}
            <div class="card card-sp p-5 text-center">
                <h5 style="color: #2B4C59;">Chưa có dữ liệu phiên học nào</h5>
                <p class="text-muted mb-0">Hãy hoàn thành ít nhất 1 phiên Pomodoro để hệ thống phân tích khung giờ vàng của bạn.</p>
            </div>
        {% else %}
            <div class="row g-4">
                <div class="col-md-6">
                    <div class="card card-sp h-100 p-3">
                        <div class="card-body">
                            <h5 class="card-title fw-bold" style="color: #3A6EA5;">Biểu Đồ Khung Giờ Vàng</h5>
                            <p class="text-muted small">Cột xanh lá nổi bật là khung giờ đạt hiệu suất cao nhất</p>
                            <canvas id="goldenHourChart"></canvas>
                        </div>
                    </div>
                </div>

                <div class="col-md-6">
                    <div class="card card-sp h-100 p-3">
                        <div class="card-body">
                            <h5 class="card-title fw-bold" style="color: #2D7D6F;">Tiến Độ Tự Học Theo Ngày</h5>
                            <p class="text-muted small">Tổng thời gian hoàn thành mỗi ngày (phút)</p>
                            <canvas id="dailyStudyChart"></canvas>
                        </div>
                    </div>
                </div>
            </div>
        {% endif %}
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script>
        const hourLabels = {{ hour_labels | tojson }};
        const hourValues = {{ hour_values | tojson }};
        const dateLabels = {{ date_labels | tojson }};
        const dateValues = {{ date_values | tojson }};

        if (hourLabels.length > 0) {
            const maxHourValue = Math.max(...hourValues);
            const barColors = hourValues.map(val =>
                val === maxHourValue ? '#A8E6CF' : '#A0C4FF'
            );

            new Chart(document.getElementById('goldenHourChart'), {
                type: 'bar',
                data: {
                    labels: hourLabels,
                    datasets: [{
                        label: 'Số phút tập trung',
                        data: hourValues,
                        backgroundColor: barColors,
                        borderRadius: 10,
                        barPercentage: 0.55
                    }]
                },
                options: {
                    responsive: true,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: '#EDF4F8' },
                            title: { display: true, text: 'Phút', color: '#5A7885' }
                        },
                        x: {
                            grid: { display: false },
                            title: { display: true, text: 'Khung giờ trong ngày', color: '#5A7885' }
                        }
                    }
                }
            });

            new Chart(document.getElementById('dailyStudyChart'), {
                type: 'line',
                data: {
                    labels: dateLabels,
                    datasets: [{
                        label: 'Tổng phút học',
                        data: dateValues,
                        borderColor: '#64DFDF',
                        backgroundColor: 'rgba(184, 242, 230, 0.35)',
                        pointBackgroundColor: '#80B3FF',
                        pointBorderColor: '#FFFFFF',
                        pointBorderWidth: 2,
                        pointRadius: 6,
                        borderWidth: 3,
                        tension: 0.38,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: '#EDF4F8' },
                            title: { display: true, text: 'Phút', color: '#5A7885' }
                        },
                        x: {
                            grid: { display: false },
                            title: { display: true, text: 'Ngày học', color: '#5A7885' }
                        }
                    }
                }
            });
        }
    </script>
    <script src="/static/js/pwa-install.js"></script>
    <script>
      if ("serviceWorker" in navigator) {
        window.addEventListener("load", () => {
          navigator.serviceWorker.register("/sw.js").catch(() => {});
        });
      }
    </script>
</body>
</html>