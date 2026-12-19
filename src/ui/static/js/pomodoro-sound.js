/*
 * StudyPacing - Hệ thống âm thanh Pomodoro & Nhạc nền tập trung (US19)
 * Sử dụng Web Audio API thuần (không phụ thuộc file âm thanh ngoài)
 */

const SOUND_SETTINGS_STORAGE_KEY = 'studypacing_sound_settings_v1';

function loadSavedSoundSettings() {
  try {
    const raw = localStorage.getItem(SOUND_SETTINGS_STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === 'object' ? parsed : null;
  } catch (e) {
    return null;
  }
}

function saveSoundSettingsToStorage(settings) {
  try {
    localStorage.setItem(SOUND_SETTINGS_STORAGE_KEY, JSON.stringify(settings));
  } catch (e) {
    // Bỏ qua lỗi quota/storage
  }
}

class PomodoroSoundManager {
    constructor() {
        this.audioCtx = null;
        this.ambientSource = null;
        this.ambientGain = null;

        // Trạng thái cấu hình mặc định (sẽ được đồng bộ từ Backend khi load trang)
        this.settings = {
            sound_type: 'none',   // 'none' | 'rain' | 'brown_noise'
            volume: 50,           // 0 -> 100
            bell_enabled: true    // true | false
        };
        const saved = loadSavedSoundSettings();
            if (saved) {
                this.settings = { ...this.settings, ...saved };
        }
        this.isPlayingAmbient = false;
        this.saveTimeout = null; // Debounce khi kéo thanh trượt âm lượng
    }

    /**
     * Khởi tạo hoặc đánh thức AudioContext (bắt buộc theo chính sách trình duyệt)
     */
    initContext() {
        if (!this.audioCtx) {
            const AudioContextClass = window.AudioContext || window.webkitAudioContext;
            this.audioCtx = new AudioContextClass();
        }
        if (this.audioCtx.state === 'suspended') {
            this.audioCtx.resume();
        }
    }

    /**
     * Quy đổi mức âm lượng 0-100 sang thang Gain (0.0 - 1.0)
     */
    getNormalizedVolume() {
        return Math.max(0, Math.min(1, this.settings.volume / 100));
    }

    /**
     * 1. CHUÔNG BÁO HẾT GIỜ (Hợp âm C5 - E5 - G5 êm dịu)
     * @param {boolean} forceTest - Bỏ qua trạng thái tắt chuông nếu bấm nút [Nghe thử]
     */
    playBell(forceTest = false) {
        if (!this.settings.bell_enabled && !forceTest) return;

        this.initContext();
        const now = this.audioCtx.currentTime;
        const masterVol = this.getNormalizedVolume();
        // Nếu âm lượng đang để 0 mà bấm Nghe thử, phát mức tối thiểu 0.3 để người dùng nghe thấy
        const gainLevel = (forceTest && masterVol === 0) ? 0.3 : Math.max(0.15, masterVol * 0.6);

        // Các tần số hợp âm Đô trưởng (Hz): C5, E5, G5
        const frequencies = [523.25, 659.25, 783.99];

        frequencies.forEach((freq, index) => {
            const osc = this.audioCtx.createOscillator();
            const gainNode = this.audioCtx.createGain();

            osc.type = 'sine'; // Sóng sin cho âm thanh ấm, không chói tai
            const startTime = now + index * 0.12; // Đánh rải nhẹ từng nốt

            osc.frequency.setValueAtTime(freq, startTime);

            // Đường bao âm lượng (Attack nhanh, Decay ngân dài 1.5s)
            gainNode.gain.setValueAtTime(0.001, startTime);
            gainNode.gain.exponentialRampToValueAtTime(gainLevel, startTime + 0.05);
            gainNode.gain.exponentialRampToValueAtTime(0.0001, startTime + 1.6);

            osc.connect(gainNode);
            gainNode.connect(this.audioCtx.destination);

            osc.start(startTime);
            osc.stop(startTime + 1.65);
        });
    }

    /**
     * 2. TẠO BỘ ĐỆM NHIỄU CHO NHẠC NỀN TẬP TRUNG
     */
    createNoiseBuffer(type) {
        const bufferSize = this.audioCtx.sampleRate * 2; // 2 giây lặp lại
        const buffer = this.audioCtx.createBuffer(1, bufferSize, this.audioCtx.sampleRate);
        const output = buffer.getChannelData(0);

        if (type === 'brown_noise') {
            // Thuật toán tích phân nhiễu trắng tạo Brown Noise (trầm ấm như tiếng thác nước xa)
            let lastOut = 0.0;
            for (let i = 0; i < bufferSize; i++) {
                const white = Math.random() * 2 - 1;
                output[i] = (lastOut + (0.02 * white)) / 1.02;
                lastOut = output[i];
                output[i] *= 3.5; // Bù biên độ sau khi làm mượt
            }
        } else {
            // White Noise thô làm nền cho tiếng mưa
            for (let i = 0; i < bufferSize; i++) {
                output[i] = Math.random() * 2 - 1;
            }
        }
        return buffer;
    }

    /**
     * Bắt đầu phát nhạc nền theo loại ('rain' hoặc 'brown_noise')
     */
    startAmbient(type) {
        this.stopAmbient(); // Dừng luồng cũ nếu đang chạy

        if (!type || type === 'none') {
            this.settings.sound_type = 'none';
            return;
        }

        this.initContext();
        this.settings.sound_type = type;

        const source = this.audioCtx.createBufferSource();
        source.buffer = this.createNoiseBuffer(type);
        source.loop = true;

        const gainNode = this.audioCtx.createGain();
        // Nhạc nền nên dịu hơn chuông báo (nhân hệ số 0.35)
        gainNode.gain.setValueAtTime(this.getNormalizedVolume() * 0.35, this.audioCtx.currentTime);

        if (type === 'rain') {
            // Lọc tần số kiểu tiếng mưa rơi rào rào
            const bandpass = this.audioCtx.createBiquadFilter();
            bandpass.type = 'bandpass';
            bandpass.frequency.setValueAtTime(950, this.audioCtx.currentTime);
            bandpass.Q.setValueAtTime(0.7, this.audioCtx.currentTime);

            const lowpass = this.audioCtx.createBiquadFilter();
            lowpass.type = 'lowpass';
            lowpass.frequency.setValueAtTime(2800, this.audioCtx.currentTime);

            source.connect(bandpass);
            bandpass.connect(lowpass);
            lowpass.connect(gainNode);
        } else if (type === 'brown_noise') {
            // Lọc thông thấp giữ lại dải trầm sâu của Brown Noise
            const lowpass = this.audioCtx.createBiquadFilter();
            lowpass.type = 'lowpass';
            lowpass.frequency.setValueAtTime(420, this.audioCtx.currentTime);

            source.connect(lowpass);
            lowpass.connect(gainNode);
        }

        gainNode.connect(this.audioCtx.destination);
        source.start(0);

        this.ambientSource = source;
        this.ambientGain = gainNode;
        this.isPlayingAmbient = true;
    }

    /**
     * Dừng nhạc nền hiện tại
     */
    stopAmbient() {
        if (this.ambientSource) {
            try {
                this.ambientSource.stop();
                this.ambientSource.disconnect();
            } catch (e) {
                // Bỏ qua nếu node đã dừng trước đó
            }
            this.ambientSource = null;
        }
        this.isPlayingAmbient = false;
    }

    /**
     * 3. CẬP NHẬT ÂM LƯỢNG REALTIME (0 - 100)
     */
    setVolume(value) {
        this.settings.volume = parseInt(value, 10);
        if (this.ambientGain && this.audioCtx) {
            this.ambientGain.gain.setTargetAtTime(
                this.getNormalizedVolume() * 0.35,
                this.audioCtx.currentTime,
                0.05
            );
        }
        this.debouncedSaveSettings();
    }

    /**
     * Đổi chế độ nhạc nền từ Dropdown/Radio của TV4
     */
    changeAmbientType(type) {
        this.settings.sound_type = type;
        if (type === 'none') {
            this.stopAmbient();
        } else {
            this.startAmbient(type);
        }
        this.saveSettingsToServer();
    }

    /**
     * Bật / Tắt chuông báo
     */
    toggleBell(enabled) {
        this.settings.bell_enabled = Boolean(enabled);
        this.saveSettingsToServer();
    }

    /**
     * 4. ĐỒNG BỘ CẤU HÌNH VỚI API BACKEND (PUT /api/user/sound-settings)
     */
    debouncedSaveSettings() {
        clearTimeout(this.saveTimeout);
        this.saveTimeout = setTimeout(() => {
            this.saveSettingsToServer();
        }, 500); // Chờ 0.5s sau khi ngừng kéo thanh trượt mới gọi API
    }
        
async saveSettingsToServer() {
    saveSoundSettingsToStorage(this.settings);
    try {    
        const response = await fetch('/api/user/sound-settings', {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(this.settings)
            });
            if (!response.ok) {
                console.warn('Không thể lưu cấu hình âm thanh lên server:', response.status);
            }
        } catch (error) {
            console.error('Lỗi kết nối API sound-settings:', error);
        }
    }           

    /**
     * Khởi tạo cấu hình từ dữ liệu User khi tải trang & gắn sự kiện DOM
     */
    init(initialSettings = null) {
        return this.initUI(initialSettings);
    }

    initUI(initialSettings = null) {
        if (initialSettings && typeof initialSettings === 'object') {
            this.settings = { ...this.settings, ...initialSettings };
        }
        saveSoundSettingsToStorage(this.settings);
        // Lắng nghe sự kiện kết thúc phiên từ đồng hồ Pomodoro (TV2)
        window.addEventListener('pomodoro:session-end', () => {
            this.playBell(false);
        });

        // Gắn sự kiện vào các phần tử UI của TV4 (nếu tồn tại trên trang)
        const soundSelect = document.getElementById('sound-type-select');
        const volumeSlider = document.getElementById('sound-volume-slider');
        const volumeLabel = document.getElementById('sound-volume-value');
        const bellToggle = document.getElementById('bell-enabled-toggle');
        const testBellBtn = document.getElementById('btn-test-bell');

        if (soundSelect) {
            soundSelect.value = this.settings.sound_type;
            soundSelect.addEventListener('change', (e) => {
                this.changeAmbientType(e.target.value);
            });
        }

        if (volumeSlider) {
            volumeSlider.value = this.settings.volume;
            if (volumeLabel) volumeLabel.textContent = `${this.settings.volume}%`;

            volumeSlider.addEventListener('input', (e) => {
                const val = e.target.value;
                if (volumeLabel) volumeLabel.textContent = `${val}%`;
                this.setVolume(val);
            });
        }

        if (bellToggle) {
            bellToggle.checked = this.settings.bell_enabled;
            bellToggle.addEventListener('change', (e) => {
                this.toggleBell(e.target.checked);
            });
        }

        if (testBellBtn) {
            testBellBtn.addEventListener('click', () => {
                this.playBell(true);
            });
        }
    }
}

// Khởi tạo instance dùng chung toàn cục
window.pomodoroSound = new PomodoroSoundManager();