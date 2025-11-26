import six
print("six module found!")
print(f"six version: {six.__version__}")
try:
    from six.moves import _thread
    print("six.moves._thread found!")
except ImportError as e:
    print(f"ImportError: {e}")
