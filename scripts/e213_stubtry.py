import sys
from unittest import mock
for m in ('pcbnew', 'scipy', 'scipy.ndimage'):
    sys.modules[m] = mock.MagicMock()
sys.path.insert(0, 'router/core')
import guided
print('ok')
