/** M24 — routes. `/reports` is a path no other module's screens use; settings before the id, so it isn't one. */

import { Route } from "react-router-dom";

import { ReportSettings } from "./components/ReportSettings";
import { ReportsHome } from "./components/ReportsHome";
import { ReportView } from "./components/ReportView";

export const m24Routes = (
  <Route key="m24">
    <Route path="/reports" element={<ReportsHome />} />
    <Route path="/reports/settings" element={<ReportSettings />} />
    <Route path="/reports/:issueId" element={<ReportView />} />
  </Route>
);
