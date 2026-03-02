import os
from loguru import logger
from app.core.errors import PredictException, ModelLoadException
from app.core.config import MODEL_NAME, MODEL_PATH

class MachineLearningModelHandlerScore:
    model = None

    @classmethod
    def predict(cls, input_data, load_wrapper=None, method="predict"):
        clf = cls.get_model(load_wrapper)
        if hasattr(clf, method):
            return getattr(clf, method)(input_data)
        raise PredictException(f"'{method}' attribute is missing in the model")

    @classmethod
    def get_model(cls, load_wrapper):
        if cls.model is None and load_wrapper:
            cls.model = cls.load(load_wrapper)
        return cls.model

    @staticmethod
    def load(load_wrapper):
        # 构建模型路径
        model_path = os.path.join(MODEL_PATH, MODEL_NAME)
        if not os.path.exists(model_path):
            message = f"Machine learning model at {model_path} does not exist!"
            logger.error(message)
            raise FileNotFoundError(message)
        
        try:
            model = load_wrapper(model_path)
        except Exception as e:
            message = f"Failed to load model from {model_path}: {str(e)}"
            logger.error(message)
            raise ModelLoadException(message)
        
        if not model:
            message = f"Model loaded from {model_path} is None!"
            logger.error(message)
            raise ModelLoadException(message)
        
        return model