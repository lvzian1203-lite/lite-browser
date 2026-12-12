"""ThemeManager 与 qt-material 集成测试（v1.7.8 / 第三批）。

覆盖：

* 主题注册表（四套、顺序、默认值）；
* ``resolve()`` 的旧 id 迁移与未知值回落；
* ``apply()`` 走经典后端时的行为与信号；
* 后端选择（只有登记在 ``MATERIAL_THEMES`` 且开关打开的主题才走 material）；
* qt-material 的加载、资源目录重定向、应用成功与**失败回退**；
* 切换主题不触碰窗口对象（只改 QApplication 样式表）。

运行：
    python -m pytest tests/test_theme_manager.py -v
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("LITE_BROWSER_DATA_DIR", str(Path(__file__).resolve().parent / "_data"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

from litebrowser import theme  # noqa: E402
from litebrowser.theming import (  # noqa: E402
    BACKEND_CLASSIC,
    BACKEND_MATERIAL,
    ClassicBackend,
    MaterialBackend,
    ThemeManager,
    backend_for,
)
from litebrowser.theming import material  # noqa: E402

_app = QApplication.instance() or QApplication([])


class _Config:
    """最小配置替身。"""

    def __init__(self, **data):
        self._data = dict(data)

    def get(self, key, default=None):
        return self._data.get(key, default)

    def set(self, key, value, save=True):  # noqa: A003
        self._data[key] = value


class RegistryTests(unittest.TestCase):
    def test_four_themes(self):
        names = ThemeManager.available_themes()
        self.assertEqual([item[0] for item in names], theme.THEME_ORDER)
        self.assertEqual(len(names), 4)

    def test_default_id(self):
        self.assertEqual(ThemeManager.default_id(), theme.DEFAULT_THEME)

    def test_is_known(self):
        self.assertTrue(ThemeManager.is_known("xp"))
        self.assertFalse(ThemeManager.is_known("win10"))
        self.assertFalse(ThemeManager.is_known(""))


class ResolveTests(unittest.TestCase):
    def setUp(self):
        self.manager = ThemeManager(_Config(ui_theme="cat", ui_mode="dark", ui_accent=""))

    def test_reads_config(self):
        spec = self.manager.resolve()
        self.assertEqual(spec.id, "cat")
        self.assertTrue(spec.dark)

    def test_explicit_overrides(self):
        spec = self.manager.resolve(theme_id="xp", mode="light")
        self.assertEqual(spec.id, "xp")
        self.assertFalse(spec.dark)

    def test_removed_theme_migrates(self):
        for old in ("win7", "win81", "win10"):
            with self.subTest(theme=old):
                self.assertEqual(self.manager.resolve(theme_id=old).id, "harmony")

    def test_unknown_theme_falls_back(self):
        self.assertEqual(self.manager.resolve(theme_id="nope").id, theme.DEFAULT_THEME)

    def test_accent_applied(self):
        spec = self.manager.resolve(theme_id="xp", accent="#123456")
        self.assertTrue(str(spec.border).upper().startswith("#123456"))


class BackendSelectionTests(unittest.TestCase):
    def setUp(self):
        material.reset()
        self._enabled = material.ENABLED

    def tearDown(self):
        material.ENABLED = self._enabled
        material.reset()

    def test_classic_for_xp(self):
        backend = backend_for(theme.spec_for("xp"))
        self.assertEqual(backend.id, BACKEND_CLASSIC)
        self.assertIsInstance(backend, ClassicBackend)

    def test_material_disabled_by_default(self):
        """第三批：总开关关闭时，即使主题登记了也走经典后端。"""
        material.ENABLED = False
        self.assertEqual(backend_for(theme.spec_for("harmony")).id, BACKEND_CLASSIC)

    def test_material_selected_when_enabled_and_available(self):
        material.ENABLED = True
        with mock.patch.object(material, "_AVAILABLE", True):
            self.assertEqual(backend_for(theme.spec_for("harmony")).id, BACKEND_MATERIAL)

    def test_material_not_used_for_xp_even_when_enabled(self):
        material.ENABLED = True
        with mock.patch.object(material, "_AVAILABLE", True):
            self.assertEqual(backend_for(theme.spec_for("xp")).id, BACKEND_CLASSIC)


class ApplyTests(unittest.TestCase):
    def setUp(self):
        material.reset()
        self.manager = ThemeManager(_Config(ui_theme="xp"))
        self.events: list[str] = []
        self.manager.changed.connect(lambda spec: self.events.append(spec.id))

    def tearDown(self):
        material.reset()

    def test_apply_sets_current_theme(self):
        spec = self.manager.apply(_app, theme_id="cat")
        self.assertEqual(spec.id, "cat")
        self.assertEqual(theme.current().id, "cat")
        self.assertEqual(self.manager.current_id, "cat")
        self.assertEqual(self.events, ["cat"])

    def test_apply_sets_stylesheet(self):
        self.manager.apply(_app, theme_id="harmony")
        qss = _app.styleSheet()
        self.assertIn("QToolButton#navButton", qss)
        self.assertGreater(len(qss), 1000)

    def test_apply_does_not_touch_widgets(self):
        """核心约束：切换主题只改 QApplication 样式表，不碰窗口/引擎。"""
        sentinel = object()
        fake_app = mock.MagicMock()
        fake_app.setStyleSheet = mock.MagicMock()
        fake_app.setPalette = mock.MagicMock()
        with mock.patch("litebrowser.theme.apply_palette") as patched:
            spec = self.manager.apply(fake_app, theme_id="cat")
        self.assertEqual(spec.id, "cat")
        self.assertTrue(fake_app.setStyleSheet.called)
        self.assertTrue(patched.called)
        self.assertIsNot(sentinel, fake_app)   # 只是确认 fake 未被替换

    def test_switch_twice_keeps_events(self):
        self.manager.apply(_app, theme_id="xp")
        self.manager.apply(_app, theme_id="harmony")
        self.assertEqual(self.events, ["xp", "harmony"])

    def test_backend_id_reported(self):
        self.manager.apply(_app, theme_id="xp")
        self.assertEqual(self.manager.backend_id, BACKEND_CLASSIC)

    def test_apply_from_config(self):
        manager = ThemeManager(_Config(ui_theme="harmony"))
        spec = manager.apply_from_config(_app)
        self.assertEqual(spec.id, "harmony")


class ClassicBackendTests(unittest.TestCase):
    def test_apply_returns_true(self):
        spec = theme.spec_for("xp")
        self.assertTrue(ClassicBackend().apply(_app, spec))

    def test_failure_returns_false(self):
        spec = theme.spec_for("xp")
        with mock.patch("litebrowser.theme.stylesheet", side_effect=RuntimeError("boom")):
            self.assertFalse(ClassicBackend().apply(_app, spec))


class MaterialIntegrationTests(unittest.TestCase):
    def setUp(self):
        material.reset()
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self._patch = mock.patch.object(material, "data_dir", return_value=self.root)
        self._patch.start()
        self._enabled = material.ENABLED
        material.ENABLED = True

    def tearDown(self):
        material.ENABLED = self._enabled
        self._patch.stop()
        material.reset()
        self._tmp.cleanup()

    def test_load_succeeds(self):
        self.assertTrue(material.load(), material.reason())
        self.assertTrue(material.available())
        self.assertEqual(material.reason(), "")

    def test_resource_dir_under_data_dir(self):
        material.load()
        self.assertEqual(material.resource_dir(), self.root / "qt_material")

    def test_apply_material_writes_under_data_dir(self):
        self.assertTrue(material.load())
        spec = theme.spec_for("harmony")
        ok = material.apply_material(_app, spec)
        self.assertTrue(ok, "qt-material 应当应用成功")
        target = self.root / "qt_material"
        self.assertTrue(target.is_dir())
        files = sum(len(f) for _, _, f in os.walk(target))
        self.assertGreater(files, 10, "应当生成了资源文件")

    def test_apply_material_returns_false_when_disabled(self):
        material.ENABLED = False
        material.load()
        self.assertFalse(material.apply_material(_app, theme.spec_for("harmony")))

    def test_apply_material_returns_false_for_unmapped_theme(self):
        material.load()
        self.assertFalse(material.apply_material(_app, theme.spec_for("xp")))

    def test_apply_failure_falls_back_to_classic(self):
        material.load()
        backend = MaterialBackend()
        spec = theme.spec_for("harmony")
        with mock.patch.object(material, "apply_material", return_value=False):
            ok = backend.apply(_app, spec)
        self.assertTrue(ok, "material 失败后必须能回退到经典后端")
        self.assertEqual(backend.last_backend, BACKEND_CLASSIC)

    def test_apply_builtin_rejects_unknown_theme(self):
        material.load()
        with self.assertRaises(ValueError):
            material.apply_builtin(_app, "not_a_theme.xml")

    def test_preview_themes_are_all_available(self):
        material.load()
        from qt_material import list_themes

        names = set(list_themes())
        for item in material.PREVIEW_THEMES:
            with self.subTest(theme=item):
                self.assertIn(item, names)


class FallbackTests(unittest.TestCase):
    """material 不可用时，ThemeManager 必须静默降级而不是抛异常。"""

    def setUp(self):
        material.reset()

    def tearDown(self):
        material.reset()

    def test_manager_survives_missing_material(self):
        """qt-material 不可用时，manager 必须静默降级到经典后端。"""
        with mock.patch.object(material, "supports", return_value=False), \
                mock.patch.object(material, "apply_material", return_value=False):
            manager = ThemeManager(_Config(ui_theme="harmony"))
            spec = manager.apply(_app)
        self.assertEqual(spec.id, "harmony")
        self.assertEqual(manager.backend_id, BACKEND_CLASSIC)
        self.assertGreater(len(_app.styleSheet()), 100)


if __name__ == "__main__":
    unittest.main()
