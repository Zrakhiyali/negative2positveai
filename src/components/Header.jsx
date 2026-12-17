
import { Bell, Search, Sparkles } from "lucide-react";

function Header() {
  return (
    <header className="header">

      <div>
 <h2>استودیوی ترمیم تصاویر</h2>
<p>با استفاده از روش‌های پردازش تصویر، خاطرات ارزشمند خود را احیا کنید.</p>
      </div>

      <div className="header-actions">

        <div className="search-box">
          <Search size={17} />
          <input placeholder="Search..." />
        </div>

        <button className="icon-button">
          <Bell size={19} />
        </button>

        <button className="upgrade-button">
          <Sparkles size={17} />
      استودیوی حرفه‌ای
        </button>

      </div>

    </header>
  );
}

export default Header;
