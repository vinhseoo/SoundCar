import { ArrowRight, Database, Cpu, Search, BarChart2, CheckCircle2, TrendingUp, TrendingDown } from 'lucide-react'

const FEATURES = [
  {
    name: 'Zero-Crossing Rate',
    abbr: 'ZCR',
    color: '#3b82f6',
    formula: 'ZCR = Σ |sgn[x(n)] − sgn[x(n−1)]| / 2N',
    what: 'ZCR đếm số lần tín hiệu âm thanh đi qua giá trị 0 (đổi chiều từ dương sang âm hoặc ngược lại) trong một đơn vị thời gian. Hãy tưởng tượng bạn vẽ đồ thị sóng âm — mỗi lần đường đồ thị cắt trục ngang là một lần "đổi dấu". Con số này đếm tần suất đó.',
    high: {
      label: 'ZCR cao',
      meaning: 'Tín hiệu dao động nhanh, liên tục, phức tạp.',
      example: 'Động cơ đang tăng tốc mạnh, chạy ở vòng tua cao (2000+ RPM), có tiếng rít kim loại hoặc tiếng nhiễu xen kẽ.',
    },
    low: {
      label: 'ZCR thấp',
      meaning: 'Tín hiệu đổi chiều ít, sóng âm mượt và đều đặn.',
      example: 'Động cơ chạy không tải (idle), ở vòng tua thấp (1000 RPM), tiếng êm và nhịp nhàng.',
    },
    why: 'ZCR giúp phân biệt các chế độ hoạt động của động cơ: càng nhiều dao động phụ (rung, tiếng ồn cơ học) thì ZCR càng cao. Hai động cơ có ZCR tương tự thường đang ở trạng thái vận hành giống nhau.',
  },
  {
    name: 'Root Mean Square Energy',
    abbr: 'RMSE',
    color: '#8b5cf6',
    formula: 'RMSE = √( Σ x(n)² / N )',
    what: 'RMSE đo mức năng lượng trung bình của âm thanh theo thời gian. Về bản chất, nó tính "diện tích trung bình" của sóng âm khi bình phương — giúp phản ánh độ mạnh yếu thực sự của âm thanh, không bị ảnh hưởng bởi việc tín hiệu dương hay âm.',
    high: {
      label: 'RMSE cao',
      meaning: 'Âm thanh có năng lượng lớn, phát ra mạnh.',
      example: 'Động cơ đang tải nặng, tăng tốc đột ngột, hoặc chạy ở tốc độ cao. Tiếng xe tải, xe thể thao đang tăng ga.',
    },
    low: {
      label: 'RMSE thấp',
      meaning: 'Âm thanh yếu, phát ra nhẹ.',
      example: 'Động cơ nhỏ chạy không tải, xe hybrid hoạt động ở chế độ điện, hoặc xe đang giảm tốc.',
    },
    why: 'RMSE là chỉ số trực tiếp nhất để so sánh cường độ âm thanh. Cùng một loại động cơ, RMSE thay đổi rõ ràng theo mức RPM — nên đây là đặc trưng quan trọng để phân biệt chế độ vận hành.',
  },
  {
    name: 'Spectral Centroid',
    abbr: 'Centroid',
    color: '#10b981',
    formula: 'C = Σ(k × |X(k)|) / Σ|X(k)|',
    what: 'Spectral Centroid tính "trọng tâm" của phổ tần số — tương tự như tìm điểm cân bằng trên một bập bênh mà hai đầu là tần số cao và tần số thấp. Nếu âm thanh chủ yếu là bass thì trọng tâm nghiêng về bên trái (tần thấp); nếu nhiều tiếng cao thì nghiêng về phải (tần cao).',
    high: {
      label: 'Centroid cao',
      meaning: 'Năng lượng tập trung ở tần số cao, âm thanh "sáng" và sắc.',
      example: 'Động cơ xăng vòng tua cao, xe thể thao, động cơ có tiếng rít tua-bin hoặc tiếng kim loại chà xát.',
    },
    low: {
      label: 'Centroid thấp',
      meaning: 'Năng lượng tập trung ở tần số thấp, âm thanh "tối" và trầm.',
      example: 'Động cơ diesel lớn, xe tải, động cơ chạy êm ở vòng tua thấp — tiếng ầm ầm đều đặn.',
    },
    why: 'Centroid là "màu sắc" của âm thanh. Hai động cơ dù có cùng âm lượng (RMSE) nhưng centroid khác nhau sẽ có chất âm hoàn toàn khác nhau. Đây là đặc trưng giúp phân biệt loại động cơ (xăng vs diesel, nhỏ vs lớn).',
  },
  {
    name: 'Spectral Bandwidth',
    abbr: 'Bandwidth',
    color: '#f59e0b',
    formula: 'BW = √( Σ((f − C)² × |X(f)|) / Σ|X(f)|)',
    what: 'Spectral Bandwidth đo mức độ "lan rộng" của phổ tần số xung quanh điểm trọng tâm (Centroid). Nếu Centroid là trọng tâm, thì Bandwidth là bán kính xung quanh trọng tâm đó — phổ rộng nghĩa là năng lượng trải đều nhiều dải tần, phổ hẹp nghĩa là năng lượng tập trung vào một vùng tần số nhất định.',
    high: {
      label: 'Bandwidth cao',
      meaning: 'Phổ tần số trải rộng, âm thanh có nhiều thành phần khác nhau.',
      example: 'Động cơ cũ hoặc có hư hỏng, nhiều bộ phận rung cùng lúc ở các tần số khác nhau, tiếng "hổng" hoặc gõ bất thường.',
    },
    low: {
      label: 'Bandwidth thấp',
      meaning: 'Phổ tần số tập trung hẹp, âm thanh đồng đều và nhất quán.',
      example: 'Động cơ mới, được bảo dưỡng tốt, hoạt động ổn định — tiếng đều đều, không có âm lạ.',
    },
    why: 'Bandwidth phản ánh "sức khỏe" và độ phức tạp cơ học của động cơ. Cùng loại động cơ, nếu Bandwidth tăng đột biến có thể là dấu hiệu có sự cố. Đây là đặc trưng quan trọng cho mục đích chẩn đoán lỗi động cơ qua âm thanh.',
  },
]

const STEPS = [
  {
    icon: Database,
    title: '1. Thu thập & tiền xử lý',
    color: '#3b82f6',
    items: [
      '152 file .wav — 16 hãng xe, 33 model, 3 mức vòng tua (1000 / 1500 / 2000 RPM)',
      'Chuẩn hóa độ dài: cắt hoặc đệm về đúng 10 giây',
      'Tần số lấy mẫu (Sample rate): 22,050 Hz, 1 kênh âm thanh (mono)',
    ],
  },
  {
    icon: Cpu,
    title: '2. Trích xuất đặc trưng',
    color: '#8b5cf6',
    items: [
      'Chia file thành các frame ngắn (512 mẫu ≈ 23ms mỗi frame)',
      'Tính ZCR, RMSE, Spectral Centroid, Spectral Bandwidth cho từng frame',
      'Lấy giá trị trung bình (mean) của toàn bộ frame làm đặc trưng đại diện cho file',
      'Kết quả: mỗi file được biểu diễn bằng 1 vector 4 chiều [zcr, rmse, centroid, bandwidth]',
    ],
  },
  {
    icon: BarChart2,
    title: '3. Chuẩn hóa (Min-Max Normalization)',
    color: '#10b981',
    items: [
      'Vấn đề: 4 đặc trưng có đơn vị và khoảng giá trị rất khác nhau (VD: centroid ~ 1000 Hz, ZCR ~ 0.09)',
      'Giải pháp: Min-Max Normalization — x\' = (x − min) / (max − min)',
      'Kết quả: tất cả giá trị được kéo về khoảng [0, 1], giúp so sánh công bằng',
      'Cập nhật cột zcr_norm, rmse_norm, centroid_norm, bandwidth_norm trong MySQL',
    ],
  },
  {
    icon: Search,
    title: '4. Tìm kiếm tiếng động cơ tương đồng',
    color: '#f59e0b',
    items: [
      'Nhận file âm thanh đầu vào → tiền xử lý (10 giây) → trích xuất 4 đặc trưng',
      'Chuẩn hóa vector của file query theo phân phối của toàn bộ cơ sở dữ liệu',
      'Tính Cosine Similarity giữa vector query và từng record trong DB (duyệt toàn bộ)',
      'Sắp xếp giảm dần theo độ tương đồng → trả về 5 file giống nhất',
    ],
  },
]

export default function About() {
  return (
    <div className="p-6 space-y-8 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold text-white">Về hệ thống</h1>
        <p className="text-gray-500 text-sm mt-1">Sơ đồ khối, quy trình xử lý, giải thích chi tiết các đặc trưng âm học và thuật toán tìm kiếm</p>
      </div>

      {/* Block diagram */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
        <h2 className="text-sm font-semibold text-gray-300 mb-6">Sơ đồ khối hệ thống</h2>
        <div className="flex flex-wrap items-center gap-2">
          {STEPS.map(({ icon: Icon, title, color }, i) => (
            <div key={i} className="flex items-center gap-2">
              <div className="bg-gray-800 border border-gray-700 rounded-xl p-4 w-44">
                <Icon size={20} style={{ color }} className="mb-2" />
                <p className="text-xs font-semibold text-gray-200 leading-tight">{title}</p>
              </div>
              {i < STEPS.length - 1 && <ArrowRight size={18} className="text-gray-600 flex-shrink-0" />}
            </div>
          ))}
        </div>
      </div>

      {/* Process steps detail */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
        <h2 className="text-sm font-semibold text-gray-300 mb-5">Quy trình chi tiết</h2>
        <div className="space-y-5">
          {STEPS.map(({ icon: Icon, title, color, items }, i) => (
            <div key={i} className="flex gap-4">
              <div
                className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 mt-0.5"
                style={{ backgroundColor: color + '22', border: `1px solid ${color}44` }}
              >
                <Icon size={14} style={{ color }} />
              </div>
              <div>
                <p className="text-sm font-medium text-gray-200 mb-2">{title}</p>
                <ul className="space-y-1">
                  {items.map((item, j) => (
                    <li key={j} className="flex items-start gap-2 text-xs text-gray-500">
                      <CheckCircle2 size={11} className="text-gray-600 mt-0.5 flex-shrink-0" />
                      <span>{item}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Cosine similarity */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
        <h2 className="text-sm font-semibold text-gray-300 mb-3">Thuật toán tìm kiếm — Độ tương đồng Cosine (Cosine Similarity)</h2>
        <p className="text-xs text-gray-500 mb-4 leading-relaxed">
          Thay vì đo khoảng cách thẳng giữa hai điểm (như Euclidean), Cosine Similarity đo <span className="text-gray-300">góc giữa hai vector</span>.
          Hai vector cùng hướng (góc = 0°) → similarity = 1 (giống hệt nhau). Hai vector vuông góc → similarity = 0 (hoàn toàn khác nhau).
          Phương pháp này không bị ảnh hưởng bởi độ lớn tuyệt đối, chỉ quan tâm đến "hình dạng" của vector đặc trưng.
        </p>
        <div className="bg-gray-950 rounded-lg p-4 font-mono text-sm text-center text-gray-300 mb-4">
          sim(A, B) = (A · B) / (‖A‖ × ‖B‖)
        </div>
        <div className="grid grid-cols-2 gap-4 text-xs text-gray-500">
          <div className="space-y-2">
            <p className="text-gray-400 font-medium">Ưu điểm</p>
            <ul className="space-y-1.5">
              <li className="flex gap-2"><CheckCircle2 size={11} className="text-emerald-600 mt-0.5 flex-shrink-0" /><span>Không bị ảnh hưởng bởi độ lớn vector — chỉ quan tâm "hình dạng"</span></li>
              <li className="flex gap-2"><CheckCircle2 size={11} className="text-emerald-600 mt-0.5 flex-shrink-0" /><span>Kết quả trong khoảng [0, 1] sau khi normalize — dễ diễn giải thành %</span></li>
              <li className="flex gap-2"><CheckCircle2 size={11} className="text-emerald-600 mt-0.5 flex-shrink-0" /><span>Hoạt động tốt với vector đặc trưng đã chuẩn hóa min-max</span></li>
            </ul>
          </div>
          <div className="space-y-2">
            <p className="text-gray-400 font-medium">Hạn chế</p>
            <ul className="space-y-1.5">
              <li className="flex gap-2"><span className="text-red-600 mt-0.5 flex-shrink-0">•</span><span>Duyệt tuyến tính O(n) — với 152 file vẫn nhanh, nhưng nếu dataset lên đến hàng triệu file sẽ chậm</span></li>
              <li className="flex gap-2"><span className="text-red-600 mt-0.5 flex-shrink-0">•</span><span>Bỏ qua thông tin về độ lớn tuyệt đối — hai file cùng "hình dạng" nhưng âm lượng rất khác nhau vẫn cho similarity cao</span></li>
            </ul>
          </div>
        </div>
      </div>

      {/* Feature explanations */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
        <h2 className="text-sm font-semibold text-gray-300 mb-2">Giải thích 4 đặc trưng âm học</h2>
        <p className="text-xs text-gray-500 mb-5">
          Mỗi file âm thanh được biểu diễn bằng 4 con số (vector đặc trưng). Bốn con số này được chọn để phản ánh
          các khía cạnh khác nhau của âm thanh động cơ: dao động, năng lượng, tông âm, và độ phức tạp.
        </p>
        <div className="space-y-5">
          {FEATURES.map(f => (
            <div key={f.abbr} className="bg-gray-950 border border-gray-800 rounded-xl p-5 space-y-4">
              {/* Header */}
              <div className="flex items-center gap-3">
                <span className="w-4 h-4 rounded-full flex-shrink-0" style={{ backgroundColor: f.color }} />
                <div>
                  <span className="text-white font-bold text-sm">{f.name}</span>
                  <span className="ml-2 text-xs px-2 py-0.5 rounded font-mono" style={{ backgroundColor: f.color + '22', color: f.color }}>
                    {f.abbr}
                  </span>
                </div>
              </div>

              {/* Formula */}
              <div className="bg-gray-900 rounded-lg px-4 py-2.5 font-mono text-xs text-gray-400 text-center">
                {f.formula}
              </div>

              {/* Plain language */}
              <div>
                <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-1.5">Đặc trưng này đo gì?</p>
                <p className="text-xs text-gray-400 leading-relaxed">{f.what}</p>
              </div>

              {/* High vs Low */}
              <div className="grid grid-cols-2 gap-3">
                <div className="bg-emerald-950/30 border border-emerald-900/40 rounded-lg p-3 space-y-1.5">
                  <div className="flex items-center gap-1.5">
                    <TrendingUp size={12} className="text-emerald-500" />
                    <span className="text-xs font-semibold text-emerald-400">{f.high.label}</span>
                  </div>
                  <p className="text-xs text-gray-400">{f.high.meaning}</p>
                  <p className="text-xs text-gray-500 italic">Ví dụ: {f.high.example}</p>
                </div>
                <div className="bg-blue-950/30 border border-blue-900/40 rounded-lg p-3 space-y-1.5">
                  <div className="flex items-center gap-1.5">
                    <TrendingDown size={12} className="text-blue-400" />
                    <span className="text-xs font-semibold text-blue-400">{f.low.label}</span>
                  </div>
                  <p className="text-xs text-gray-400">{f.low.meaning}</p>
                  <p className="text-xs text-gray-500 italic">Ví dụ: {f.low.example}</p>
                </div>
              </div>

              {/* Why useful */}
              <div className="border-t border-gray-800 pt-3">
                <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-1.5">Tại sao dùng đặc trưng này?</p>
                <p className="text-xs text-gray-500 leading-relaxed">{f.why}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Tech stack */}
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
        <h2 className="text-sm font-semibold text-gray-300 mb-4">Công nghệ sử dụng</h2>
        <div className="grid grid-cols-2 gap-4 text-xs">
          <div className="space-y-2">
            <p className="text-gray-500 uppercase tracking-wider text-xs font-semibold">Backend (Máy chủ)</p>
            {[
              ['Python 3', 'Ngôn ngữ lập trình chính'],
              ['FastAPI', 'Framework API — xử lý request từ giao diện'],
              ['librosa', 'Thư viện xử lý âm thanh — trích xuất đặc trưng'],
              ['numpy / scipy', 'Tính toán ma trận, vector, thống kê'],
              ['MySQL 8.0', 'Cơ sở dữ liệu lưu trữ metadata & đặc trưng'],
              ['python-dotenv', 'Đọc cấu hình từ file .env (bảo mật thông tin kết nối)'],
            ].map(([name, desc]) => (
              <div key={name} className="flex items-start gap-2 text-gray-400">
                <span className="w-1.5 h-1.5 rounded-full bg-blue-500 mt-1.5 flex-shrink-0" />
                <span><span className="text-gray-200">{name}</span> — {desc}</span>
              </div>
            ))}
          </div>
          <div className="space-y-2">
            <p className="text-gray-500 uppercase tracking-wider text-xs font-semibold">Frontend (Giao diện)</p>
            {[
              ['React + TypeScript', 'Framework xây dựng giao diện, type-safe'],
              ['Vite', 'Build tool — khởi động nhanh, hot reload'],
              ['Tailwind CSS', 'Styling utility-first — thiết kế nhanh'],
              ['Recharts', 'Thư viện vẽ biểu đồ — radar, scatter, bar, line'],
              ['React Router v6', 'Điều hướng giữa các trang trong ứng dụng'],
              ['Axios', 'Gọi API từ frontend đến backend'],
            ].map(([name, desc]) => (
              <div key={name} className="flex items-start gap-2 text-gray-400">
                <span className="w-1.5 h-1.5 rounded-full bg-purple-500 mt-1.5 flex-shrink-0" />
                <span><span className="text-gray-200">{name}</span> — {desc}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
