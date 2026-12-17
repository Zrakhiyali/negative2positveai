
import {
  BrowserRouter,
  Routes,
  Route,
} from "react-router-dom";
import DashboardLayout from "./layouts/DashboardLayout";

import ImageProcessing from "./pages/ImageProcessing";

function App() {
  return (
    <BrowserRouter>
      <Routes>

        <Route element={<DashboardLayout />}>

          <Route
            path="/"
            element={<ImageProcessing />}
          />

          <Route
            path="/history"
            element={<h1>تاریخچه پردازش‌ها</h1>}
          />

          <Route
            path="/settings"
            element={<h1>تنظیمات</h1>}
          />

        </Route>

      </Routes>
    </BrowserRouter>
  );
}

export default App;
