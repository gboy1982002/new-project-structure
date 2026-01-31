#!/usr/bin/env python3
"""
运行所有测试的脚本
"""
import unittest
import sys
import os
import subprocess
from pathlib import Path

def run_tests():
    """运行所有测试"""
    print("🔍 Running Auto Video Editor Tests")
    print("="*50)
    
    # 获取项目根目录
    project_root = Path(__file__).parent
    tests_dir = project_root / "tests"
    
    if not tests_dir.exists():
        print(f"❌ Tests directory not found: {tests_dir}")
        return False
    
    # 发现并运行所有测试
    loader = unittest.TestLoader()
    suite = loader.discover(str(tests_dir), pattern='test_*.py')
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出测试结果摘要
    print("\n" + "="*50)
    print("📊 TEST RESULTS SUMMARY")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.failures:
        print("\n❌ FAILURES:")
        for test, traceback in result.failures:
            print(f"  {test}: {traceback}")
    
    if result.errors:
        print("\n💥 ERRORS:")
        for test, traceback in result.errors:
            print(f"  {test}: {traceback}")
    
    success = result.wasSuccessful()
    print(f"\n{'✅ ALL TESTS PASSED!' if success else '❌ SOME TESTS FAILED!'}")
    
    return success

def run_pytest():
    """使用pytest运行测试（如果可用）"""
    try:
        import pytest
        print("🔍 Running tests with pytest...")
        exit_code = pytest.main(["tests/", "-v"])
        return exit_code == 0
    except ImportError:
        print("⚠️  pytest not found, falling back to unittest")
        return run_tests()

if __name__ == "__main__":
    # 切换到项目根目录
    os.chdir(Path(__file__).parent)
    
    # 尝试使用pytest，如果不可用则使用unittest
    success = run_pytest()
    
    sys.exit(0 if success else 1)