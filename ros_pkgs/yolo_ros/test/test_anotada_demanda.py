"""24/12: la imagen anotada se dibuja solo si alguien la mira. Callback real, sin ROS."""
import ast
from pathlib import Path
import time
from types import SimpleNamespace
from unittest.mock import Mock


def test_dibuja_solo_si_alguien_la_mira():
    archivo = Path(__file__).resolve().parents[1] / 'yolo_ros' / 'detector_node.py'
    nodo = next(x for x in ast.parse(archivo.read_text()).body
                if isinstance(x, ast.ClassDef) and x.name == 'DetectorNode')
    metodo = next(x for x in nodo.body
                  if isinstance(x, ast.FunctionDef) and x.name == 'al_recibir')
    entorno = {'rclpy': SimpleNamespace(ok=lambda: True), 'time': time,
               'Detection2DArray': lambda: SimpleNamespace(detections=[])}
    exec(compile(ast.Module(body=[metodo], type_ignores=[]), str(archivo), 'exec'), entorno)
    detector = Mock(frames=0, t0=time.perf_counter(), anotada=True)
    cajas = detector.model.predict.return_value = [Mock()]
    for campo in ('xywh', 'cls', 'conf'):
        getattr(cajas[0].boxes, campo).tolist.return_value = []
    for suscriptores, dibujadas in ((0, 0), (1, 1)):
        detector.pub_img.get_subscription_count.return_value = suscriptores
        entorno['al_recibir'](detector, SimpleNamespace(header=object()))
        assert cajas[0].plot.call_count == dibujadas
        assert detector.pub_img.publish.call_count == dibujadas
    assert detector.pub_det.publish.call_count == 2  # las detecciones salen siempre
