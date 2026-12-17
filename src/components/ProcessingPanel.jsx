
import {
  RefreshCw,
  Droplets,
  BarChart3,
  Settings2
} from "lucide-react";

const methods = [
  {
    id: "positive",
    title: " تبدیل نگاتیو به پوزیتیو",
    description: "تبدیل نگاتیو به پوزیتیو تبدیل تصویر نگاتیو فیلم به تصویر مثبت.",
    icon: RefreshCw,
    color: "purple",
    tag: "وارونگی رنگ"
  },
  {
    id: "gaussian",
    title: "فیلتر گاوسی",
    description: "کاهش نویز تصویر با استفاده از کانولوشن گاوسی.",
    icon: Droplets,
    color: "blue",
    tag: "کاهش نویز "
  },
  {
    id: "histogram",
    title: "همسان‌سازی هیستوگرام",
    description: "بهبود کنتراست و روشنایی تصویر.",
    icon: BarChart3,
    color: "orange",
    tag: "بهبود کنتراست"
  }
];

function ProcessingPanel({
  selectedMethod,
  onMethodChange,
  onProcess,
  isProcessing
}) {
  return (
    <section className="processing-section">

      <div className="section-heading">
        <div>
        <h3>روش‌های پردازش تصویر</h3>
<p>برای پردازش تصویر خود، یکی از روش‌ها را انتخاب کنید.</p>
        </div>
      </div>

      <div className="processing-grid">

        {methods.map((method) => {
          const Icon = method.icon;

          return (
            <div
              key={method.id}
              className={`processing-card ${
                selectedMethod === method.id ? "selected" : ""
              }`}
              onClick={() => onMethodChange(method.id)}
            >

              <div className={`method-icon ${method.color}`}>
                <Icon size={24} />
              </div>

              <span className="method-tag">
                {method.tag}
              </span>

              <h4>{method.title}</h4>

              <p>{method.description}</p>

              <div className="card-footer">
                <span>
                  {selectedMethod === method.id
                    ? "انتخاب شد!"
                    : "انتخاب کردن"}
                </span>

                <Settings2 size={17} />
              </div>

            </div>
          );
        })}

      </div>

      <button
        className="process-button"
        onClick={onProcess}
        disabled={isProcessing}
      >
        <RefreshCw size={18} />
        {isProcessing ? "در حال پردازش..." : "پردازش عکس"}
      </button>

    </section>
  );
}

export default ProcessingPanel;
