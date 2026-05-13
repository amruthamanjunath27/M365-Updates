"""Azure Function App for Microsoft 365 update monitoring with daily timer trigger."""
import logging
import json
import azure.functions as func
from datetime import datetime
from main import M365UpdateMonitor

app = func.FunctionApp()

@app.timer_trigger(schedule="0 0 10 * * *", arg_name="mytimer", run_on_startup=False,
                  use_monitor=False) 
def daily_m365_monitor(mytimer: func.TimerRequest) -> None:
    """
    Azure Function triggered daily at 10:00 AM UTC to monitor Microsoft 365 updates.
    CRON expression: "0 0 10 * * *" means:
    - Second: 0
    - Minute: 0  
    - Hour: 10 (10 AM UTC)
    - Day: * (every day)
    - Month: * (every month)
    - Day of week: * (every day of week)
    """
    utc_timestamp = datetime.utcnow().replace(tzinfo=None).isoformat()
    
    if mytimer.past_due:
        logging.info('The timer is past due!')

    logging.info(f'Microsoft 365 update monitor executed at {utc_timestamp}')
    
    try:
        # Initialize and run the monitor
        monitor = M365UpdateMonitor()
        result = monitor.run(since_hours=24)
        
        # Log the results
        logging.info(f"Monitor completed successfully. Found {result['total_updates']} updates")
        
        if result['total_updates'] > 0:
            logging.info("Updates found and Teams notification sent")
        else:
            logging.info("No new updates found")
            
    except Exception as e:
        logging.error(f"Error in daily monitor execution: {str(e)}")
        raise

@app.http_trigger(route="manual-trigger", auth_level=func.AuthLevel.FUNCTION)
def manual_trigger(req: func.HttpRequest) -> func.HttpResponse:
    """Manual HTTP trigger for testing the monitor functionality."""
    logging.info('Manual trigger received')
    
    try:
        # Get hours parameter from query string, default to 24
        hours_param = req.params.get('hours', '24')
        since_hours = int(hours_param)
        
        monitor = M365UpdateMonitor()
        result = monitor.run(since_hours=since_hours)
        
        return func.HttpResponse(
            json.dumps(result, indent=2),
            status_code=200,
            mimetype="application/json"
        )
        
    except ValueError:
        error_msg = f"Invalid hours parameter: {hours_param.replace(chr(10), '').replace(chr(13), '')}"
        logging.error(error_msg)
        return func.HttpResponse(error_msg, status_code=400)
        
    except Exception as e:
        error_msg = f"Error executing manual trigger: {str(e).replace(chr(10), '').replace(chr(13), '')}"
        logging.error(error_msg)
        return func.HttpResponse(error_msg, status_code=500)

@app.http_trigger(route="webhook", auth_level=func.AuthLevel.FUNCTION)
def webhook_trigger(req: func.HttpRequest) -> func.HttpResponse:
    """Webhook trigger for external systems to request updates."""
    logging.info('Webhook trigger received')
    
    try:
        monitor = M365UpdateMonitor()
        result = monitor.run(since_hours=1)  # Check last hour for webhook calls
        
        return func.HttpResponse(
            json.dumps({"status": "success", "updates_found": result['total_updates']}),
            status_code=200,
            mimetype="application/json"
        )
        
    except Exception as e:
        logging.error(f"Webhook trigger error: {str(e)}")
        return func.HttpResponse(
            json.dumps({"status": "error", "message": str(e)}),
            status_code=500,
            mimetype="application/json"
        )

@app.timer_trigger(schedule="0 */4 * * * *", arg_name="timer", run_on_startup=False)
def hourly_check(timer: func.TimerRequest) -> None:
    """Check for updates every 4 hours."""
    logging.info('Hourly check triggered')
    
    try:
        monitor = M365UpdateMonitor()
        result = monitor.run(since_hours=4)
        logging.info(f"Hourly check completed. Found {result['total_updates']} updates")
        
    except Exception as e:
        logging.error(f"Hourly check error: {str(e).replace(chr(10), '').replace(chr(13), '')}")
        raise

@app.queue_trigger(arg_name="msg", queue_name="m365-updates", connection="AzureWebJobsStorage")
def queue_processor(msg: func.QueueMessage) -> None:
    """Process messages from Azure Storage Queue."""
    logging.info(f'Queue message received: {msg.get_body().decode()}')
    
    try:
        message_data = json.loads(msg.get_body().decode())
        hours = message_data.get('hours', 24)
        
        monitor = M365UpdateMonitor()
        result = monitor.run(since_hours=hours)
        logging.info(f"Queue processing completed. Found {result['total_updates']} updates")
        
    except Exception as e:
        logging.error(f"Queue processing error: {str(e).replace(chr(10), '').replace(chr(13), '')}")
        raise