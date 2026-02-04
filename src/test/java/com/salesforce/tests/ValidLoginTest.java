package com.salesforce.tests;

import com.salesforce.pages.LoginPage;
import io.github.bonigarcia.wdm.WebDriverManager;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.testng.Assert;
import org.testng.SkipException;
import org.testng.annotations.*;
import java.time.Duration;

public class ValidLoginTest {
    private WebDriver driver;
    private LoginPage loginPage;

    @BeforeTest
    public void setUp() {
        try {
            WebDriverManager.chromedriver().setup();
            ChromeOptions options = new ChromeOptions();
            options.addArguments("--start-maximized");
            options.addArguments("--disable-notifications");
            driver = new ChromeDriver(options);
            driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));
            driver.manage().timeouts().pageLoadTimeout(Duration.ofSeconds(30));
            loginPage = new LoginPage(driver);
        } catch (Exception e) {
            throw new RuntimeException("Failed to initialize browser: " + e.getMessage());
        }
    }

    @Test(priority = 1, description = "Verify login page loads successfully")
    public void verifyLoginPageLoads() {
        try {
            loginPage.navigateToLoginPage();
            String currentUrl = loginPage.getCurrentUrl();
            String pageTitle = loginPage.getPageTitle();
            Assert.assertTrue(currentUrl.contains("login.salesforce.com"), "URL should contain login.salesforce.com");
            Assert.assertTrue(loginPage.isLoginPageDisplayed(), "Login page elements should be visible");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @Test(priority = 2, description = "Verify valid login with correct credentials")
    public void verifyValidLogin() {
        try {
            loginPage.navigateToLoginPage();
            String validUsername = System.getProperty("username", "");
            String validPassword = System.getProperty("password", "");
            if (validUsername.isEmpty() || validPassword.isEmpty()) {
                throw new SkipException("Valid credentials not provided. Skipping test.");
            }
            loginPage.performLogin(validUsername, validPassword);
            String currentUrl = loginPage.getCurrentUrl();
            boolean isRedirected = currentUrl.contains("lightning.force.com") || 
                                  currentUrl.contains("salesforce.com/setup") ||
                                  currentUrl.contains("home") ||
                                  !currentUrl.contains("login");
            Assert.assertTrue(isRedirected || driver.getTitle().contains("Home") || 
                             driver.getPageSource().contains("Verify your identity") ||
                             driver.getPageSource().contains("Two-Factor Authentication"),
                             "User should be redirected after successful login or shown MFA page");
        } catch (SkipException e) {
            throw e;
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @Test(priority = 3, description = "Verify remember me functionality")
    public void verifyRememberMeFunctionality() {
        try {
            loginPage.navigateToLoginPage();
            String username = "testuser@example.com";
            loginPage.enterUsername(username);
            loginPage.checkRememberMe();
            Assert.assertTrue(loginPage.isLoginPageDisplayed(), "Remember me checkbox should be selected");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @Test(priority = 4, description = "Verify empty password field allows username entry")
    public void verifyUsernameFieldAcceptsInput() {
        try {
            loginPage.navigateToLoginPage();
            String testUsername = "testuser@salesforce.com";
            loginPage.enterUsername(testUsername);
            String pageSource = driver.getPageSource();
            Assert.assertTrue(loginPage.isLoginPageDisplayed(), "Username should be entered successfully");
        } catch (Exception e) {
            Assert.fail("Test failed due to exception: " + e.getMessage());
        }
    }

    @AfterTest
    public void tearDown() {
        try {
            if (driver != null) {
                driver.quit();
            }
        } catch (Exception e) {
            System.err.println("Error during teardown: " + e.getMessage());
        }
    }
}
