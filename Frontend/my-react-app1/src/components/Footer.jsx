import { useTranslation } from "react-i18next";
import "./Footer.css";

function Footer() {
  const { t } = useTranslation();
  return (
    <footer className="footer">
      <p>{t("footer")}</p>
    </footer>
  );
}

export default Footer;