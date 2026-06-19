import logging
import json
import os
import sys
from logging.handlers import RotatingFileHandler
from datetime import datetime


class JSONFormatter(logging.Formatter):
    """JSON 格式的日志格式化器"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_data, ensure_ascii=False)


def setup_logging():
    """配置日志系统"""
    log_level = os.getenv("LOG_LEVEL", "INFO")
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    
    # 根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level))
    
    # 清除已有的处理器
    root_logger.handlers = []
    
    # JSON 格式化器
    json_formatter = JSONFormatter()
    
    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(json_formatter)
    root_logger.addHandler(console_handler)
    
    # 文件处理器（轮转）
    file_handler = RotatingFileHandler(
        filename=os.path.join(log_dir, "app.log"),
        maxBytes=10485760,  # 10MB
        backupCount=5,
    )
    file_handler.setFormatter(json_formatter)
    root_logger.addHandler(file_handler)
    
    # 错误日志文件
    error_handler = RotatingFileHandler(
        filename=os.path.join(log_dir, "error.log"),
        maxBytes=10485760,  # 10MB
        backupCount=5,
        level=logging.ERROR,
    )
    error_handler.setFormatter(json_formatter)
    root_logger.addHandler(error_handler)
    
    return root_logger


logger = setup_logging()
