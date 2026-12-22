"""词库结构自检的最小回归测试。

重点盯一个坑：同名 key 的值是对象/数组时，若确属同层，后写会整块覆盖前写、
前块的规则一条都不生效。旧版脚本把它当成「值相同=冗余，可删一条」，照着提示
删掉的可能是唯一生效的那块。但脚本按括号栈判层级，正则密集时栈会漂移、把不同
页面的同名块误判成同层，所以这类只提示人工核对：不判失败，也不给删除建议。
"""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
import check_userscript as cu  # noqa: E402


def body(page_block: str) -> str:
    return (
        "var I18N = {};\n\n"
        "var page = {\n"
        + page_block
        + "};\n\n"
        "(function (window, document) {\n"
        "})(window, document);\n"
    )


class CheckDictTest(unittest.TestCase):
    def test_block_level_duplicate_is_hint_not_delete(self):
        issues = cu.check_dict(body(
            '    "repo": {\n'
            '        "title": {\n'
            '            "static": {"A": "甲"},\n'
            '        },\n'
            '        "title": {\n'
            '            "regexp": [],\n'
            '        },\n'
            '    },\n'
        ))
        self.assertEqual(len(issues), 1, issues)
        self.assertTrue(issues[0].startswith("[提示]"), issues[0])
        self.assertIn("整块覆盖", issues[0])
        # 旧逻辑给的建议是「可删一条」，照做可能把生效的块删掉
        self.assertNotIn("可删", issues[0])
        # 不计入「需修」，CI 的 --strict 不会被这种疑似误报判红
        self.assertFalse(issues[0].startswith(("[失败]", "[冲突]")))

    def test_scalar_same_value_is_redundant(self):
        issues = cu.check_dict(body(
            '    "repo": {\n'
            '        "for": "for",\n'
            '        "for": "for",\n'
            '    },\n'
        ))
        self.assertEqual(len(issues), 1, issues)
        self.assertTrue(issues[0].startswith("[冗余]"), issues[0])

    def test_scalar_different_value_is_conflict(self):
        issues = cu.check_dict(body(
            '    "repo": {\n'
            '        "of": "的",\n'
            '        "of": "之",\n'
            '    },\n'
        ))
        self.assertEqual(len(issues), 1, issues)
        self.assertTrue(issues[0].startswith("[冲突]"), issues[0])
        self.assertIn("值不同", issues[0])

    def test_template_literal_is_not_parsed_as_keys(self):
        # 反引号模板字符串里的 "b": "1" 不是词库 key；旧逻辑会误报同层冲突
        issues = cu.check_dict(body(
            '    "tip": {\n'
            '        "a": `示例 ${"b": "1", "b": "2"}`,\n'
            '        "c": "3",\n'
            '    },\n'
        ))
        self.assertEqual(issues, [], issues)



if __name__ == "__main__":
    unittest.main()
